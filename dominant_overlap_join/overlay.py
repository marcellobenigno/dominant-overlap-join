# -*- coding: utf-8 -*-
"""
Geometry side of the join: validation, area measurement, spatial index and the loop over
the input features. No Processing parameters here (see algorithm.py) and no access to the
project's layers: it only reads the two feature sources it receives, which may run in a
background thread.

CRS and area
------------
* Intersections are computed in the CRS of the **input** layer: overlay geometries are
  transformed into it (with the transformation context of the project), so the output keeps
  the input geometries untouched.
* Areas are measured with QgsDistanceArea, following the measurement settings of the
  project (Project > Properties > General > Measurements), like the $area expression:
    1. project with an ellipsoid -> ellipsoidal areas on that ellipsoid, whatever the CRS of
       the layers (degrees, metres, feet...). QGIS reports the project ellipsoid only when
       the project has a CRS; a project without CRS counts as "None / Planimetric";
    2. project without ellipsoid ("None / Planimetric"):
       - input layer in a projected CRS -> planar areas in its units (m², ft²...). Only
         ratios of areas of the same input feature are used (coverage and winner), and the
         scale of a projection barely changes within one feature, so they stay correct;
       - input layer in a geographic CRS -> ellipsoidal areas on the ellipsoid of that CRS
         (WGS 84 if unknown), because "square degrees" shrink towards the poles and are not
         comparable even within one feature.
  Measured on an ellipsoid, two halves that are exactly symmetric in a projected plane are
  not exactly equal (the scale factor varies across the feature, ~1e-7 of the area for a
  100 m parcel in UTM): the default tie tolerance (core.DEFAULT_TIE_TOLERANCE) covers this.
* If neither layer has a valid CRS, both are taken as being in the same unknown planar
  units and areas are planar (a warning is logged). If only one of them has a CRS, the join
  is refused: the coordinates could not be related.
"""
import math

from qgis.core import (QgsCoordinateTransform, QgsCsException, QgsDistanceArea, QgsFeature,
                       QgsFeatureRequest, QgsGeometry, QgsProcessingFeatureSource,
                       QgsSpatialIndex, QgsWkbTypes)

from . import core
from .compat import (tr, FAST_INSERT, GEOM_POLYGON, SKIP_GEOMETRY_VALIDATION, VALIDATOR_GEOS,
                     geometry_type)

FALLBACK_ELLIPSOID = "EPSG:7030"        # WGS 84

# results of check_geometry
OK, MISSING, EMPTY, NOT_POLYGON, INVALID = "ok", "missing", "empty", "not_polygon", "invalid"


class JoinError(Exception):
    """A problem with the data that stops the join, with a message for the user."""


# =============================================================================
# Geometry checks
# =============================================================================
def check_geometry(geometry):
    """(code, detail) for one feature geometry; nothing is repaired."""
    if geometry is None or geometry.isNull():
        return MISSING, ""
    if geometry.isEmpty():
        return EMPTY, ""
    if geometry.type() != GEOM_POLYGON:
        return NOT_POLYGON, QgsWkbTypes.displayString(geometry.wkbType())
    errors = geometry.validateGeometry(VALIDATOR_GEOS)
    if errors:
        return INVALID, errors[0].what()
    return OK, ""


def is_polygon_source(source):
    return geometry_type(source.wkbType()) == GEOM_POLYGON


def polygonal_part(geometry):
    """Only the polygon parts of an intersection result (GEOS may return points or lines
    where the polygons only touch, or a collection mixing them); None when there are none."""
    if geometry is None or geometry.isNull() or geometry.isEmpty():
        return None
    if geometry.type() == GEOM_POLYGON:
        return geometry
    if QgsWkbTypes.isMultiType(geometry.wkbType()) or geometry.isMultipart():
        parts = [g for g in geometry.asGeometryCollection()
                 if not g.isEmpty() and g.type() == GEOM_POLYGON]
        if parts:
            return QgsGeometry.collectGeometry(parts)
    return None


def describe_problem(code, detail):
    if code == NOT_POLYGON:
        return tr("not a polygon ({type})").format(type=detail)
    return detail or tr("invalid geometry")


# =============================================================================
# Area
# =============================================================================
class AreaCalculator:
    """QgsDistanceArea set up as described in the module docstring."""

    def __init__(self, crs, transform_context, project_ellipsoid):
        self.da = QgsDistanceArea()
        self.description = ""
        if not crs.isValid():
            self.description = tr("planar areas in the (unknown) units of the layers: neither "
                                  "layer has a CRS")
            return
        self.da.setSourceCrs(crs, transform_context)
        choices = []
        if project_ellipsoid and project_ellipsoid.upper() != "NONE":
            choices.append((project_ellipsoid, tr("ellipsoid of the project")))
        elif not crs.isGeographic():
            self.da.setEllipsoid("NONE")
            self.description = tr("planar areas in the units of {crs} (the project has no "
                                  "ellipsoid)").format(crs=_crs_name(crs))
            return
        if crs.ellipsoidAcronym():
            choices.append((crs.ellipsoidAcronym(),
                            tr("ellipsoid of the input layer's geographic CRS")))
        choices.append((FALLBACK_ELLIPSOID, tr("WGS 84 ellipsoid (fallback)")))
        for acronym, why in choices:
            if self.da.setEllipsoid(acronym) and self.da.willUseEllipsoid():
                self.description = tr("ellipsoidal areas on {ellipsoid} — {why}").format(
                    ellipsoid=acronym, why=why)
                return
        self.da.setEllipsoid("NONE")
        self.description = tr("planar areas in the units of {crs}: no ellipsoid could be "
                              "used").format(crs=_crs_name(crs))

    def area(self, geometry):
        value = self.da.measureArea(geometry)
        return value if math.isfinite(value) else float("nan")


# =============================================================================
# The join
# =============================================================================
class Counts:
    def __init__(self):
        self.by_status = {s: 0 for s in core.STATUSES}
        self.below_half = 0                 # assigned with coverage < 50 %
        self.min_percent = None
        self.skipped_overlay = 0            # overlay features without geometry
        self.multipart_input = 0
        self.multipart_overlay = 0

    def add(self, decision):
        self.by_status[decision.status] += 1
        if decision.status == core.ASSIGNED:
            if decision.percent < 50:
                self.below_half += 1
            if self.min_percent is None or decision.percent < self.min_percent:
                self.min_percent = decision.percent


def _features(source, request=None):
    """Features exactly as stored: the Processing setting 'invalid features filtering' is
    bypassed because this plugin reports invalid geometries itself and never skips them.
    (A plain layer or provider, used from Python, never filters.)"""
    request = request or QgsFeatureRequest()
    if isinstance(source, QgsProcessingFeatureSource):
        return source.getFeatures(request, SKIP_GEOMETRY_VALIDATION)
    return source.getFeatures(request)


def _check_source(source, feedback, step):
    """Validates every feature of a source; features without geometry are allowed (input:
    no_geometry status; overlay: ignored). Returns ([(fid, message)], multipart count)."""
    problems, multipart = [], 0
    total = source.featureCount()
    for i, feature in enumerate(_features(source)):
        if feedback.isCanceled():
            break
        code, detail = check_geometry(feature.geometry())
        if code in (NOT_POLYGON, INVALID):
            problems.append((feature.id(), describe_problem(code, detail)))
        elif code == OK and feature.geometry().isMultipart():
            multipart += 1
        if total > 0 and i % 200 == 0:
            step(i / total)
    return problems, multipart


def problems_message(found):
    """Text listing the invalid features of each layer: found = [(label, layer, problems)]."""
    lines = [tr("Invalid geometries found: nothing was written. Fix them (e.g. with Vector > "
                "Geometry Tools > Fix Geometries or Check Validity) and run again.")]
    for label, layer_name, problems in found:
        if problems:
            lines.append(tr("{label} '{layer}': {n} feature(s) — feature ids: {ids}").format(
                label=label, layer=layer_name, n=len(problems),
                ids=core.format_ids(fid for fid, _ in problems)))
            for fid, why in problems[:10]:
                lines.append(f"  • id {fid}: {why}")
            if len(problems) > 10:
                lines.append(tr("  • … see the log for the complete list"))
    return "\n".join(lines)


class DominantOverlap:
    """The join in two steps, so that nothing is written when the data is rejected:

        join = DominantOverlap(input_source, overlay_source, field_name, ...)
        join.prepare(feedback)      # checks, validation, spatial index (raises JoinError)
        ...create the output sink...
        counts = join.write(sink, out_fields, tie_tolerance, feedback)
    """

    def __init__(self, input_source, overlay_source, field_name, transform_context,
                 project_ellipsoid):
        self.input = input_source
        self.overlay = overlay_source
        self.field_name = field_name
        self.transform_context = transform_context
        self.project_ellipsoid = project_ellipsoid
        self.counts = Counts()
        self.index = QgsSpatialIndex()
        self.geometries, self.values = {}, {}
        self.calc = None
        self.input_label, self.overlay_label = tr("Input layer"), tr("Overlay layer")

    # ---- step 1 ------------------------------------------------------------------------
    def prepare(self, feedback):
        """Returns False when cancelled. Progress 0–35 %."""
        for source, label in ((self.input, self.input_label),
                              (self.overlay, self.overlay_label)):
            if not is_polygon_source(source):
                raise JoinError(tr("{label} '{layer}' is not a polygon layer ({type}). Only "
                                   "polygon layers are accepted.").format(
                    label=label, layer=source.sourceName(),
                    type=QgsWkbTypes.displayString(source.wkbType())))
        field_index = self.overlay.fields().lookupField(self.field_name)
        if field_index < 0:
            raise JoinError(tr("Field '{field}' does not exist in the overlay layer.").format(
                field=self.field_name))
        transform = self._setup_crs(feedback)

        # validation (0–20 %)
        feedback.setProgressText(tr("Validating geometries…"))
        in_problems, self.counts.multipart_input = _check_source(
            self.input, feedback, lambda r: feedback.setProgress(10 * r))
        ov_problems, self.counts.multipart_overlay = _check_source(
            self.overlay, feedback, lambda r: feedback.setProgress(10 + 10 * r))
        if feedback.isCanceled():
            return False
        if in_problems or ov_problems:
            found = [(self.input_label, self.input.sourceName(), in_problems),
                     (self.overlay_label, self.overlay.sourceName(), ov_problems)]
            for label, layer_name, problems in found:
                for fid, why in problems:
                    feedback.reportError(f"{label} '{layer_name}' — id {fid}: {why}")
            raise JoinError(problems_message(found))

        # spatial index of the overlay, in the input CRS (20–35 %)
        feedback.setProgressText(tr("Indexing the overlay layer…"))
        failed = []
        total = self.overlay.featureCount()
        for i, feature in enumerate(_features(self.overlay)):
            if feedback.isCanceled():
                return False
            geometry = QgsGeometry(feature.geometry())
            if geometry.isNull() or geometry.isEmpty():
                self.counts.skipped_overlay += 1
                continue
            if transform is not None:
                try:
                    geometry.transform(transform)
                except QgsCsException:
                    failed.append(feature.id())
                    continue
            fid = feature.id()
            self.geometries[fid] = geometry
            self.values[fid] = feature.attributes()[field_index]
            self.index.addFeature(fid, geometry.boundingBox())
            if total > 0 and i % 200 == 0:
                feedback.setProgress(20 + 15 * i / total)
        if failed:
            raise JoinError(tr("{n} overlay feature(s) could not be transformed to the CRS "
                               "of the input layer (coordinates outside the area of use?). "
                               "Feature ids: {ids}").format(n=len(failed),
                                                            ids=core.format_ids(failed)))
        if self.counts.skipped_overlay:
            feedback.pushWarning(tr("{n} overlay feature(s) without geometry were "
                                    "ignored.").format(n=self.counts.skipped_overlay))
        return True

    def _setup_crs(self, feedback):
        """Area calculator and overlay -> input transformation (None if not needed)."""
        in_crs, ov_crs = self.input.sourceCrs(), self.overlay.sourceCrs()
        if in_crs.isValid() != ov_crs.isValid():
            missing = self.input_label if not in_crs.isValid() else self.overlay_label
            raise JoinError(tr("{label} has no coordinate reference system (CRS), the other "
                               "layer has one: set the layer CRS (Layer Properties > Source) "
                               "and run again.").format(label=missing))
        self.calc = AreaCalculator(in_crs, self.transform_context, self.project_ellipsoid)
        feedback.pushInfo(tr("Area measurement: {how}.").format(how=self.calc.description))
        if not in_crs.isValid():
            feedback.pushWarning(self.calc.description)
        if in_crs.isValid() and in_crs != ov_crs:
            feedback.pushInfo(tr("Overlay geometries are transformed from {src} to {dst} (CRS "
                                 "of the input layer).").format(src=_crs_name(ov_crs),
                                                                dst=_crs_name(in_crs)))
            return QgsCoordinateTransform(ov_crs, in_crs, self.transform_context)
        return None

    # ---- step 2 ------------------------------------------------------------------------
    def write(self, sink, out_fields, tie_tolerance, feedback, labels=None):
        """One output feature per input feature (progress 35–100 %); labels: {status: value
        written}, English codes by default. Returns the Counts (incomplete if cancelled)."""
        labels = labels or core.status_labels("en")
        feedback.setProgressText(tr("Measuring intersections…"))
        total = self.input.featureCount()
        for i, feature in enumerate(_features(self.input)):
            if feedback.isCanceled():
                break
            decision = self.decide(feature, tie_tolerance)
            self.counts.add(decision)
            out = QgsFeature(out_fields)
            out.setGeometry(feature.geometry())
            assigned = decision.status == core.ASSIGNED
            out.setAttributes(feature.attributes() + [
                self.values[decision.key] if assigned else None,
                round(decision.percent, 6) if assigned else None,
                labels[decision.status]])
            if not sink.addFeature(out, FAST_INSERT):
                raise JoinError(tr("Could not write feature {fid} to the output: "
                                   "{error}").format(fid=feature.id(), error=_sink_error(sink)))
            if total > 0 and i % 50 == 0:
                feedback.setProgress(35 + 65 * i / total)
        else:
            feedback.setProgress(100)
        return self.counts

    def decide(self, feature, tie_tolerance):
        """Decision for one input feature."""
        geometry = feature.geometry()
        if geometry.isNull() or geometry.isEmpty():
            return core.Decision(core.NO_GEOMETRY, None, None, 0)
        input_area = self.calc.area(geometry)
        if not (input_area > 0):
            return core.Decision(core.NO_GEOMETRY, None, None, 0)
        candidates = self.index.intersects(geometry.boundingBox())
        if not candidates:
            return core.Decision(core.NO_INTERSECTION, None, None, 0)
        engine = QgsGeometry.createGeometryEngine(geometry.constGet())
        engine.prepareGeometry()
        overlaps = []
        for fid in candidates:
            other = self.geometries[fid]
            if not engine.intersects(other.constGet()):     # bounding boxes only touched
                continue
            intersection = geometry.intersection(other)
            if intersection.isNull():
                raise JoinError(tr("The intersection of input feature {a} with overlay "
                                   "feature {b} failed ({error}).").format(
                    a=feature.id(), b=fid, error=intersection.lastError() or tr("unknown error")))
            part = polygonal_part(intersection)
            if part is not None:
                overlaps.append((fid, self.calc.area(part)))
        return core.decide(input_area, overlaps, tie_tolerance)


def _crs_name(crs):
    return crs.authid() or crs.description()


def _sink_error(sink):
    try:
        return sink.lastError()
    except AttributeError:
        return ""
