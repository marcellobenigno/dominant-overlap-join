# -*- coding: utf-8 -*-
"""
Processing algorithm 'Dominant overlap join'. Being a Processing algorithm gives, with no
extra code: layer/field pickers limited to polygon layers, 'selected features only', output
to a temporary layer or any file/database format with 'open output file after running',
progress, cancel, a background task (QgsProcessingAlgRunnerTask, a QgsTask) that does not
freeze QGIS, batch mode, the Graphical Modeler and processing.run().

The geometry work is in overlay.py; the decision rules and field names in core.py.
"""
import os

from qgis.PyQt.QtGui import QColor, QIcon
from qgis.core import (QgsCategorizedSymbolRenderer, QgsFields,
                       QgsProcessingAlgorithm, QgsProcessingException,
                       QgsProcessingLayerPostProcessorInterface, QgsProcessingOutputNumber,
                       QgsProcessingOutputLayerDefinition, QgsProperty,
                       QgsProcessingParameterFeatureSink, QgsProcessingParameterFeatureSource,
                       QgsProcessingParameterField, QgsProcessingParameterNumber,
                       QgsProcessingParameterString, QgsRendererCategory, QgsSymbol,
                       QgsField, QgsVectorLayer)

from . import core
from .compat import tr, field, ui_locale, NUMBER_DOUBLE, SOURCE_POLYGON
from .overlay import DominantOverlap, JoinError

FOLDER = os.path.dirname(__file__)


def destination_text(value, context):
    """Where the output goes (path or URI), only to pick field names that fit the format.
    Not parameterAsOutputLayer(): for a temporary output it registers an extra
    'memory:Output layer' to load on completion, which Processing then reports as a layer
    'not correctly generated'."""
    if isinstance(value, QgsProcessingOutputLayerDefinition):
        value = value.sink
    if isinstance(value, QgsProperty):
        value, _ = value.valueAsString(context.expressionContext(), "")
    return str(value or "")


def icon():
    svg = os.path.join(FOLDER, "icons", "icon.svg")
    return QIcon(svg if os.path.exists(svg) else os.path.join(FOLDER, "icons", "icon.png"))


class DominantOverlapJoin(QgsProcessingAlgorithm):
    INPUT, OVERLAY, FIELD = "INPUT", "OVERLAY", "FIELD"
    TOLERANCE, FIELD_NAME, OUTPUT = "TIE_TOLERANCE", "FIELD_NAME", "OUTPUT"
    ASSIGNED, TIES = "ASSIGNED", "TIES"
    NO_INTERSECTION, NO_GEOMETRY = "NO_INTERSECTION", "NO_GEOMETRY"

    def tr(self, text):
        return tr(text)

    def createInstance(self):
        return type(self)()

    def name(self):
        return "join"

    def displayName(self):
        return tr("Dominant overlap join")

    def group(self):
        return ""

    def groupId(self):
        return ""

    def icon(self):
        return icon()

    def tags(self):
        return [t.strip() for t in tr(
            "join, largest overlap, intersection, area, majority, dominant, attribute, "
            "overlay, polygon, coverage").split(",")]

    def shortHelpString(self):
        return tr(
            "<p>Copies the <b>input</b> polygons to a new layer and adds the value of a field "
            "of the <b>overlay</b> polygon that covers the <b>largest area</b> of each input "
            "polygon.</p>"
            "<p>New fields: the transferred value (named after the overlay field, or as "
            "chosen), <b>dom_pct</b> (percentage of the input polygon covered by the winner) "
            "and <b>dom_status</b>:</p><ul>"
            "<li><b>assigned</b> — a single overlay polygon has the largest intersection;</li>"
            "<li><b>tie</b> — two or more overlay polygons tie for the largest "
            "intersection (within the tie tolerance): value and percentage are left empty;</li>"
            "<li><b>no_intersection</b> — no intersection with positive area;</li>"
            "<li><b>no_geometry</b> — the input feature has no geometry or it is empty.</li>"
            "</ul>"
            "<p>The status values are in Portuguese (atribuido, empate, sem_intersecao, "
            "sem_geometria) when the QGIS interface is in Portuguese.</p>"
            "<p><b>Attention:</b> there is no minimum coverage. The largest intersection wins "
            "even if it is small (15 % beats 10 %), so check <b>dom_pct</b>: the winner may "
            "cover only a small part of the input polygon.</p>"
            "<p><b>Tie tolerance</b>, in percentage points of the input polygon's area: two "
            "intersections whose areas differ by this much or less are a tie. The default, "
            "0.001, is 1 part in 100 000 of the area (0.1 m² for a 1 ha parcel): it only "
            "absorbs rounding noise.</p>"
            "<p><b>Areas</b> follow the project's measurement settings, like $area: on the "
            "project ellipsoid if there is one; otherwise planar in a projected input CRS, or "
            "on the CRS ellipsoid for a geographic (degrees) CRS. Overlay polygons are "
            "reprojected to the input layer's CRS, so layers in different CRSs are compared "
            "correctly.</p>"
            "<p>Geometries are validated first: if any is invalid, the ids of the features "
            "and their layer are listed and nothing is written. Nothing is repaired and the "
            "source layers are not modified.</p>")

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.INPUT, tr("Input layer (features copied to the output)"), [SOURCE_POLYGON]))
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.OVERLAY, tr("Overlay layer (provides the attribute)"), [SOURCE_POLYGON]))
        self.addParameter(QgsProcessingParameterField(
            self.FIELD, tr("Overlay field to transfer"), parentLayerParameterName=self.OVERLAY))
        tolerance = QgsProcessingParameterNumber(
            self.TOLERANCE, tr("Tie tolerance (percentage points of the input polygon's area)"),
            NUMBER_DOUBLE, defaultValue=core.DEFAULT_TIE_TOLERANCE, minValue=0, maxValue=100)
        tolerance.setMetadata({"widget_wrapper": {"decimals": 6}})
        self.addParameter(tolerance)
        self.addParameter(QgsProcessingParameterString(
            self.FIELD_NAME, tr("Name of the new field (empty = name of the overlay field)"),
            optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(
            self.OUTPUT, tr("Output layer")))
        for key, text in ((self.ASSIGNED, tr("Features assigned")),
                          (self.TIES, tr("Features with a tie")),
                          (self.NO_INTERSECTION, tr("Features without intersection")),
                          (self.NO_GEOMETRY, tr("Features without geometry"))):
            self.addOutput(QgsProcessingOutputNumber(key, text))

    def processAlgorithm(self, parameters, context, feedback):
        input_source = self.parameterAsSource(parameters, self.INPUT, context)
        overlay_source = self.parameterAsSource(parameters, self.OVERLAY, context)
        if input_source is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.INPUT))
        if overlay_source is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.OVERLAY))
        field_name = self.parameterAsString(parameters, self.FIELD, context)
        tolerance = self.parameterAsDouble(parameters, self.TOLERANCE, context)
        new_name = self.parameterAsString(parameters, self.FIELD_NAME, context).strip()
        overlay_fields = overlay_source.fields()
        if overlay_fields.lookupField(field_name) < 0:
            raise QgsProcessingException(tr("Choose a field of the overlay layer to "
                                            "transfer."))
        source_field = overlay_fields.field(overlay_fields.lookupField(field_name))

        # 1. checks, validation and spatial index: nothing is created if the data is rejected
        join = DominantOverlap(input_source, overlay_source, field_name,
                               context.transformContext(), context.ellipsoid())
        try:
            if not join.prepare(feedback):
                return {}
        except JoinError as err:
            raise QgsProcessingException(str(err))

        # 2. output fields: input fields + value (type of the overlay field) + % + status
        destination = destination_text(parameters.get(self.OUTPUT), context)
        in_fields = input_source.fields()
        value_name, pct_name, status_name = core.output_names(
            in_fields.names(), new_name or field_name, destination)
        out_fields = QgsFields(in_fields)
        value_field = QgsField(source_field)
        value_field.setName(value_name)
        out_fields.append(value_field)
        out_fields.append(field(pct_name, "double", 12, 6))
        out_fields.append(field(status_name, "str", 16))
        renamed = [(a, b) for a, b in ((new_name or field_name, value_name),
                                       (core.PERCENT_FIELD, pct_name),
                                       (core.STATUS_FIELD, status_name)) if a != b]
        for wanted, used in renamed:
            feedback.pushWarning(tr("Field '{wanted}' is named '{used}' in the output (name "
                                    "already used or too long for the format).").format(
                wanted=wanted, used=used))

        # 3. output
        sink, dest_id = self.parameterAsSink(parameters, self.OUTPUT, context, out_fields,
                                             input_source.wkbType(), input_source.sourceCrs())
        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, self.OUTPUT))
        try:
            labels = core.status_labels(ui_locale())
            counts = join.write(sink, out_fields, tolerance, feedback, labels)
        except JoinError as err:
            raise QgsProcessingException(str(err))
        if feedback.isCanceled():
            return {}

        n = counts.by_status
        feedback.pushInfo("")
        feedback.pushInfo(tr("Summary: {a} assigned, {t} tie(s), {s} without intersection, "
                             "{g} without geometry.").format(
            a=n[core.ASSIGNED], t=n[core.TIE], s=n[core.NO_INTERSECTION],
            g=n[core.NO_GEOMETRY]))
        if counts.below_half:
            feedback.pushWarning(tr("{n} assigned feature(s) are covered less than 50 % by "
                                    "the winner (smallest coverage: {p:.2f} %). The largest "
                                    "intersection wins even when it is small: check the "
                                    "'{field}' field.").format(
                n=counts.below_half, p=counts.min_percent, field=pct_name))
        if counts.multipart_input or counts.multipart_overlay:
            feedback.pushInfo(tr("Multipart features (each one handled as a whole): {i} in "
                                 "the input layer, {o} in the overlay layer.").format(
                i=counts.multipart_input, o=counts.multipart_overlay))

        if context.willLoadLayerOnCompletion(dest_id):
            context.layerToLoadOnCompletionDetails(dest_id).setPostProcessor(
                StatusStyle.create(status_name, labels))
        return {self.OUTPUT: dest_id, self.ASSIGNED: n[core.ASSIGNED], self.TIES: n[core.TIE],
                self.NO_INTERSECTION: n[core.NO_INTERSECTION],
                self.NO_GEOMETRY: n[core.NO_GEOMETRY]}


class StatusStyle(QgsProcessingLayerPostProcessorInterface):
    """Output loaded into the project: categorized by status (the post-processor must stay
    alive until the layer is loaded, so the instance is kept on the class)."""
    instance = None
    COLORS = {core.ASSIGNED: "#4daf4a", core.TIE: "#ff7f00", core.NO_INTERSECTION: "#bdbdbd",
              core.NO_GEOMETRY: "#e41a1c"}

    def __init__(self, status_field, labels):
        super().__init__()
        self.status_field = status_field
        self.labels = labels

    def postProcessLayer(self, layer, context, feedback):
        if not isinstance(layer, QgsVectorLayer) or layer.fields().indexOf(
                self.status_field) < 0:
            return
        cats = []
        for status in core.STATUSES:
            value = self.labels[status]
            sym = QgsSymbol.defaultSymbol(layer.geometryType())
            sym.setColor(QColor(self.COLORS[status]))
            sym.setOpacity(0.75)
            cats.append(QgsRendererCategory(value, sym, value))
        layer.setRenderer(QgsCategorizedSymbolRenderer(self.status_field, cats))
        layer.triggerRepaint()

    @staticmethod
    def create(status_field, labels):
        StatusStyle.instance = StatusStyle(status_field, labels)
        return StatusStyle.instance
