# -*- coding: utf-8 -*-
"""Translation helper and enum aliases that work on QGIS 3.28+ (Qt5) and QGIS 4 (Qt6)."""

from qgis.PyQt.QtCore import QCoreApplication, QLocale
from qgis.core import (Qgis, QgsProcessing, QgsProcessingParameterNumber, QgsSettings,
                       QgsWkbTypes,
                       QgsFeatureSink, QgsField, QgsGeometry, QgsProcessingFeatureSource)

CONTEXT = "DominantOverlap"


def tr(text):
    return QCoreApplication.translate(CONTEXT, text)


def _first(*candidates):
    """Returns the first attribute path that exists, e.g. ('Qgis', 'WkbType', 'Polygon')."""
    for owner, *path in candidates:
        obj = owner
        try:
            for name in path:
                obj = getattr(obj, name)
            return obj
        except AttributeError:
            continue
    raise AttributeError(str(candidates[-1]))


NUMBER_DOUBLE = _first((Qgis, "ProcessingNumberParameterType", "Double"),
                       (QgsProcessingParameterNumber, "Double"))
SOURCE_POLYGON = _first((Qgis, "ProcessingSourceType", "VectorPolygon"),
                        (QgsProcessing, "TypeVectorPolygon"))
GEOM_POLYGON = _first((Qgis, "GeometryType", "Polygon"), (QgsWkbTypes, "PolygonGeometry"))
FAST_INSERT = _first((QgsFeatureSink, "Flag", "FastInsert"), (QgsFeatureSink, "FastInsert"))
SKIP_GEOMETRY_VALIDATION = _first(
    (Qgis, "ProcessingFeatureSourceFlag", "SkipGeometryValidityChecks"),
    (QgsProcessingFeatureSource, "FlagSkipGeometryValidityChecks"))
VALIDATOR_GEOS = _first((Qgis, "GeometryValidationEngine", "Geos"),
                        (QgsGeometry, "ValidatorGeos"))
MSG_WARNING = _first((Qgis, "MessageLevel", "Warning"), (Qgis, "Warning"))


def geometry_type(wkb_type):
    """Point / line / polygon / unknown / null type of a WKB type."""
    return QgsWkbTypes.geometryType(wkb_type)


def field(name, kind, length=0, precision=0):
    """QgsField for 'int', 'double' or 'str' (QMetaType on new QGIS, QVariant on old)."""
    try:
        from qgis.PyQt.QtCore import QMetaType
        t = {"int": QMetaType.Type.Int, "double": QMetaType.Type.Double,
             "str": QMetaType.Type.QString}[kind]
        return QgsField(name, t, len=length, prec=precision)
    except (TypeError, AttributeError, ImportError):
        from qgis.PyQt.QtCore import QVariant
        return QgsField(name, {"int": QVariant.Int, "double": QVariant.Double,
                               "str": QVariant.String}[kind], len=length, prec=precision)


def ui_locale():
    """Locale of the QGIS interface, e.g. 'pt_BR' (Settings > Options > General > Override
    system locale, otherwise the system locale)."""
    s = QgsSettings()
    loc = ""
    if s.value("locale/overrideFlag", False, type=bool):
        loc = s.value("locale/userLocale", "") or ""
    return loc or QLocale().name()
