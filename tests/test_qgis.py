"""
Algorithm tests inside a real, headless QGIS (Processing framework, memory layers, CRS,
ellipsoidal areas, shapefile output, style, translations).

    QT_QPA_PLATFORM=offscreen python -m pytest -v tests/test_qgis.py

Needs the QGIS Python bindings and pytest in the same Python.
"""
import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry,  # noqa: E402,E501
                       QgsMapLayer, QgsProcessingContext, QgsProcessingFeedback,
                       QgsProcessingOutputLayerDefinition, QgsProcessingUtils,
                       QgsProcessingException, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsCategorizedSymbolRenderer, QgsFeatureRequest)

APP = QgsApplication([], False)
APP.initQgis()
for p in ("/usr/share/qgis/python/plugins",
          os.path.join(QgsApplication.pkgDataPath(), "python", "plugins")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.append(p)
from processing.core.Processing import Processing  # noqa: E402
import processing  # noqa: E402

Processing.initialize()

from dominant_overlap_join.provider import DominantOverlapProvider  # noqa: E402
from dominant_overlap_join import core  # noqa: E402

PROVIDER = DominantOverlapProvider()
QgsApplication.processingRegistry().addProvider(PROVIDER)
ALG = "dominant_overlap:join"


# ---- helpers ------------------------------------------------------------------------------
def rect(x0, y0, x1, y1):
    return f"POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))"


def layer(features, fields="name:string", crs="EPSG:31984", geom="Polygon", name="layer"):
    """Memory layer from [(wkt or None, [attributes])]."""
    params = ([f"crs={crs}"] if crs else ["crs="]) + [
        f"field={f}" for f in (fields.split(",") if fields else [])]
    uri = geom + "?" + "&".join(params)
    lyr = QgsVectorLayer(uri, name, "memory")
    assert lyr.isValid()
    feats = []
    for wkt, attrs in features:
        f = QgsFeature(lyr.fields())
        if wkt is not None:
            f.setGeometry(QgsGeometry.fromWkt(wkt))
        f.setAttributes(list(attrs))
        feats.append(f)
    assert lyr.dataProvider().addFeatures(feats)[0]
    return lyr


def run(params, load=False, context=None, ellipsoid=None):
    """Runs the algorithm in the project; ellipsoid=None keeps the project setting."""
    if ellipsoid is not None:
        # QgsProject.ellipsoid() is "NONE" while the project has no CRS
        QgsProject.instance().setCrs(QgsCoordinateReferenceSystem("EPSG:31984"))
        QgsProject.instance().setEllipsoid(ellipsoid)
    context = context or QgsProcessingContext()
    context.setProject(QgsProject.instance())
    feedback = QgsProcessingFeedback()
    params = dict(params)
    params.setdefault("OUTPUT", "TEMPORARY_OUTPUT")
    if load:
        params["OUTPUT"] = QgsProcessingOutputLayerDefinition("TEMPORARY_OUTPUT",
                                                              QgsProject.instance())
    res = processing.run(ALG, params, context=context, feedback=feedback)
    out = res["OUTPUT"]
    if isinstance(out, str) and os.path.exists(out.split("|")[0]):
        out = QgsVectorLayer(out, "output", "ogr")          # file output: outlives the context
    elif not isinstance(out, QgsMapLayer):
        out = QgsProcessingUtils.mapLayerFromString(out, context)
        out = out.clone() if out is not None else out
    if load:
        for d in context.layersToLoadOnCompletion().values():
            if d.postProcessor():
                d.postProcessor().postProcessLayer(out, context, feedback)
    return res, out


def rows(out, *names):
    return [tuple(f[n] for n in names) for f in out.getFeatures()]


ZONES = [(rect(0, 0, 70, 100), ["A", 1]), (rect(70, 0, 100, 100), ["B", 2])]


@pytest.fixture(autouse=True)
def project_without_ellipsoid():
    """Each test starts with 'None / Planimetric' (QgsProject's own default)."""
    QgsProject.instance().setEllipsoid("NONE")
    yield
    QgsProject.instance().setEllipsoid("NONE")
    QgsProject.instance().setCrs(QgsCoordinateReferenceSystem())


def set_ui_locale(code):
    from qgis.core import QgsSettings
    QgsSettings().setValue("locale/overrideFlag", bool(code))
    QgsSettings().setValue("locale/userLocale", code or "")


@pytest.fixture(autouse=True)
def english_interface():
    """Status values follow the QGIS interface language: tests run in English and restore
    the user's settings afterwards."""
    from qgis.core import QgsSettings
    s = QgsSettings()
    saved = (s.value("locale/overrideFlag", None), s.value("locale/userLocale", None))
    set_ui_locale("en_US")
    yield
    for key, value in zip(("locale/overrideFlag", "locale/userLocale"), saved):
        if value is None:
            s.remove(key)
        else:
            s.setValue(key, value)


@pytest.fixture
def zones():
    return layer(ZONES, "zona:string,code:integer", name="zones")


# ---- tests ------------------------------------------------------------------------------
def test_provider_and_algorithm():
    assert [a.id() for a in PROVIDER.algorithms()] == [ALG]
    alg = PROVIDER.algorithms()[0]
    assert alg.displayName() and "largest" in alg.shortHelpString()
    assert not alg.icon().isNull()


def test_single_winner_value_percent_status(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p1"])])
    res, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    assert out.fields().names() == ["name", "zona", "dom_pct", "dom_status"]
    (name, zona, pct, status), = rows(out, "name", "zona", "dom_pct", "dom_status")
    assert (name, zona, status) == ("p1", "A", core.ASSIGNED)
    assert pct == pytest.approx(70.0, abs=1e-6)
    assert res["ASSIGNED"] == 1 and res["TIES"] == 0
    # geometry of the input preserved
    assert next(out.getFeatures()).geometry().equals(next(inp.getFeatures()).geometry())


def test_field_type_is_preserved(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p1"])])
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "code"})
    fld = out.fields().field("code")
    assert fld.type() == zones.fields().field("code").type()
    assert rows(out, "code") == [(1,)]


def test_small_winner_wins_without_threshold():
    overlay = layer([(rect(0, 0, 15, 100), ["A"]), (rect(15, 0, 25, 100), ["B"])],
                    "zona:string")
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    (zona, pct, status), = rows(out, "zona", "dom_pct", "dom_status")
    assert (zona, status) == ("A", core.ASSIGNED) and pct == pytest.approx(15.0)


def test_tie_leaves_value_and_percent_null():
    overlay = layer([(rect(0, 0, 50, 100), ["A"]), (rect(50, 0, 100, 100), ["B"])],
                    "zona:string")
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    res, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    f = next(out.getFeatures())
    assert f["dom_status"] == core.TIE
    assert _is_null(f["zona"]) and _is_null(f["dom_pct"])
    assert res["TIES"] == 1


def test_tie_tolerance_parameter():
    overlay = layer([(rect(0, 0, 51, 100), ["A"]), (rect(51, 0, 100, 100), ["B"])],
                    "zona:string")
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    # A 51 %, B 49 %: 2 points apart
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona", "TIE_TOLERANCE": 1.9})
    assert rows(out, "dom_status") == [(core.ASSIGNED,)]
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona", "TIE_TOLERANCE": 2.1})
    assert rows(out, "dom_status") == [(core.TIE,)]


def test_no_intersection_and_touching_only(zones):
    inp = layer([(rect(200, 0, 300, 100), ["far"]),          # bbox far away
                 (rect(100, 0, 150, 100), ["touch"])])       # shares only an edge with B
    res, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    for name, zona, pct, status in rows(out, "name", "zona", "dom_pct", "dom_status"):
        assert status == core.NO_INTERSECTION and _is_null(zona) and _is_null(pct), name
    assert res["NO_INTERSECTION"] == 2


def test_null_value_of_winner_is_kept_null():
    overlay = layer([(rect(0, 0, 100, 100), [None])], "zona:string")
    inp = layer([(rect(0, 0, 10, 10), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    f = next(out.getFeatures())
    assert f["dom_status"] == core.ASSIGNED and _is_null(f["zona"])
    assert f["dom_pct"] == pytest.approx(100.0)


def test_missing_and_empty_input_geometry(zones):
    inp = layer([(None, ["none"]), ("POLYGON EMPTY", ["empty"]), (rect(0, 0, 10, 10), ["ok"])])
    res, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    got = dict(rows(out, "name", "dom_status"))
    assert got == {"none": core.NO_GEOMETRY, "empty": core.NO_GEOMETRY, "ok": core.ASSIGNED}
    assert res["NO_GEOMETRY"] == 2 and out.featureCount() == 3


def test_overlay_feature_without_geometry_is_ignored():
    overlay = layer([(None, ["X"]), (rect(0, 0, 100, 100), ["A"])], "zona:string")
    inp = layer([(rect(0, 0, 10, 10), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    assert rows(out, "zona", "dom_status") == [("A", core.ASSIGNED)]


BOWTIE = "POLYGON((0 0,10 10,10 0,0 10,0 0))"


@pytest.mark.parametrize("check", ["skip", "abort", "none"])
def test_invalid_geometries_are_listed_and_stop(zones, tmp_path, check):
    """Whatever the Processing 'invalid features filtering' setting, the plugin lists the
    invalid features of each layer and writes nothing."""
    inp = layer([(rect(0, 0, 10, 10), ["ok"]), (BOWTIE, ["bad"])], name="parcels")
    overlay = layer([(BOWTIE, ["X"])] + ZONES[:1], "zona:string", name="zoning")
    context = QgsProcessingContext()
    context.setInvalidGeometryCheck({"skip": QgsFeatureRequest.GeometrySkipInvalid,
                                     "abort": QgsFeatureRequest.GeometryAbortOnInvalid,
                                     "none": QgsFeatureRequest.GeometryNoCheck}[check])
    out_path = str(tmp_path / "out.gpkg")
    with pytest.raises(QgsProcessingException) as err:
        run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona", "OUTPUT": out_path},
            context=context)
    text = str(err.value)
    assert "Input layer 'parcels'" in text and "Overlay layer 'zoning'" in text
    assert "feature ids: 2" in text and "feature ids: 1" in text
    assert "elf-intersection" in text
    assert not os.path.exists(out_path)


def test_multipart_features():
    overlay = layer([("MULTIPOLYGON(((0 0,10 0,10 10,0 10,0 0)),((20 0,30 0,30 10,20 10,20 0)))",
                      ["A"]), (rect(10, 0, 20, 10), ["B"])], "zona:string", geom="MultiPolygon")
    inp = layer([("MULTIPOLYGON(((5 0,15 0,15 10,5 10,5 0)),((25 0,30 0,30 10,25 10,25 0)))",
                  ["p"])], geom="MultiPolygon")
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    # input area 150: A covers 50 + 50 = 100, B covers 50
    (zona, pct), = rows(out, "zona", "dom_pct")
    assert zona == "A" and pct == pytest.approx(100 * 100 / 150, abs=1e-6)


def test_different_crs_gives_same_result():
    """Overlay in UTM 24S, input in geographic coordinates (SIRGAS 2000)."""
    utm, geo = QgsCoordinateReferenceSystem("EPSG:31984"), QgsCoordinateReferenceSystem(
        "EPSG:4674")
    xf = QgsCoordinateTransform(utm, geo, QgsProject.instance())
    x0, y0 = 500000, 9200000
    big = QgsGeometry.fromWkt(rect(x0, y0, x0 + 1000, y0 + 1000))
    big.transform(xf)
    inp_geo = layer([(big.asWkt(), ["p"])], crs="EPSG:4674")
    overlay_utm = layer([(rect(x0, y0, x0 + 600, y0 + 1000), ["A"]),
                         (rect(x0 + 600, y0, x0 + 2000, y0 + 1000), ["B"])], "zona:string")
    _, out = run({"INPUT": inp_geo, "OVERLAY": overlay_utm, "FIELD": "zona"})
    (zona, pct), = rows(out, "zona", "dom_pct")
    assert zona == "A" and pct == pytest.approx(60.0, abs=0.05)
    assert out.crs() == inp_geo.crs()


def test_ellipsoidal_areas_in_geographic_crs():
    """At 60° latitude, a 1°-high band south of 61° is larger on the ellipsoid than the one
    north of it, though both have the same planar area in degrees."""
    overlay = layer([(rect(0, 60, 1, 61), ["south"]), (rect(0, 61, 1, 62), ["north"])],
                    "zona:string", crs="EPSG:4326")
    inp = layer([(rect(0, 60, 1, 62), ["p"])], crs="EPSG:4326")
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    (zona, pct, status), = rows(out, "zona", "dom_pct", "dom_status")
    assert status == core.ASSIGNED and zona == "south" and 50.5 < pct < 51.5


def test_project_ellipsoid_is_used_and_halves_still_tie():
    """With an ellipsoid, halves symmetric in UTM differ by ~1e-7 of the area: still a tie
    with the default tolerance; and 70/30 gives ~70 %."""
    x0, y0 = 600000, 9200000
    overlay = layer([(rect(x0, y0, x0 + 50, y0 + 100), ["A"]),
                     (rect(x0 + 50, y0, x0 + 100, y0 + 100), ["B"])], "zona:string")
    inp = layer([(rect(x0, y0, x0 + 100, y0 + 100), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"}, ellipsoid="EPSG:7019")
    assert rows(out, "dom_status") == [(core.TIE,)]
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona", "TIE_TOLERANCE": 0},
                 ellipsoid="EPSG:7019")
    assert rows(out, "dom_status") == [(core.ASSIGNED,)]      # the ellipsoid tells them apart
    zones = layer([(rect(x0, y0, x0 + 70, y0 + 100), ["A"]),
                   (rect(x0 + 70, y0, x0 + 100, y0 + 100), ["B"])], "zona:string")
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"}, ellipsoid="EPSG:7019")
    (zona, pct), = rows(out, "zona", "dom_pct")
    assert zona == "A" and pct == pytest.approx(70.0, abs=1e-3)


def test_area_method_is_logged():
    from dominant_overlap_join.overlay import AreaCalculator
    ctx = QgsProject.instance().transformContext()
    utm, geo = QgsCoordinateReferenceSystem("EPSG:31984"), QgsCoordinateReferenceSystem(
        "EPSG:4674")
    assert "planar" in AreaCalculator(utm, ctx, "NONE").description
    assert not AreaCalculator(utm, ctx, "NONE").da.willUseEllipsoid()
    assert AreaCalculator(utm, ctx, "EPSG:7019").da.willUseEllipsoid()
    calc = AreaCalculator(geo, ctx, "NONE")                    # degrees: never planar
    assert calc.da.willUseEllipsoid() and "ellipsoidal" in calc.description
    assert "unknown" in AreaCalculator(QgsCoordinateReferenceSystem(), ctx, "").description


def test_name_collisions(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p", 1.5, "y"])],
                "zona:string,dom_pct:double,dom_status:string")
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    assert out.fields().names() == ["zona", "dom_pct", "dom_status",
                                    "zona_1", "dom_pct_1", "dom_status_1"]
    f = next(out.getFeatures())
    assert (f["zona"], f["zona_1"]) == ("p", "A")


def test_custom_field_name(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona", "FIELD_NAME": "zoning_2024"})
    assert "zoning_2024" in out.fields().names()


def test_shapefile_output(zones, tmp_path):
    inp = layer([(rect(0, 0, 100, 100), ["p"])], "name:string,dom_status:string")
    path = str(tmp_path / "result.shp")
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona", "FIELD_NAME": "zoneamento_municipal",
                  "OUTPUT": path})
    assert out.providerType() == "ogr" and os.path.exists(path)
    names = out.fields().names()
    assert all(len(n) <= 10 for n in names)
    assert names[-3:] == ["zoneamento", "dom_pct", "dom_stat_1"]
    f = next(out.getFeatures())
    assert f["zoneamento"] == "A" and f["dom_stat_1"] == core.ASSIGNED


def test_sources_are_not_modified(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    before = [(f.id(), f.attributes(), f.geometry().asWkt()) for f in inp.getFeatures()]
    run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    after = [(f.id(), f.attributes(), f.geometry().asWkt()) for f in inp.getFeatures()]
    assert before == after and inp.fields().names() == ["name"]
    assert zones.fields().names() == ["zona", "code"] and zones.featureCount() == 2


def test_non_polygon_layer_is_rejected(zones):
    lines = layer([("LINESTRING(0 0,10 10)", ["l"])], geom="LineString")
    with pytest.raises(QgsProcessingException) as err:
        run({"INPUT": lines, "OVERLAY": zones, "FIELD": "zona"})
    assert "polygon" in str(err.value).lower()


def test_layer_without_crs_is_rejected_when_the_other_has_one(zones):
    inp = layer([(rect(0, 0, 10, 10), ["p"])], crs=None)
    with pytest.raises(QgsProcessingException) as err:
        run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"})
    assert "CRS" in str(err.value)


def test_both_layers_without_crs_use_planar_areas():
    inp = layer([(rect(0, 0, 100, 100), ["p"])], crs=None)
    overlay = layer(ZONES, "zona:string,code:integer", crs=None)
    _, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "zona"})
    assert rows(out, "zona", "dom_status") == [("A", core.ASSIGNED)]


def test_spatial_index_with_many_features():
    """Grid of 30 x 30 overlay cells, input polygons shifted by 0.3 cell: each one is
    dominated by the cell holding 0.7 x 0.7 of it."""
    overlay = layer([(rect(i, j, i + 1, j + 1), [f"{i}-{j}"]) for i in range(30)
                     for j in range(30)], "cell:string", crs="EPSG:31984")
    inp = layer([(rect(i + 0.3, j + 0.3, i + 1.3, j + 1.3), [f"{i}-{j}"]) for i in range(29)
                 for j in range(29)])
    res, out = run({"INPUT": inp, "OVERLAY": overlay, "FIELD": "cell"})
    assert res["ASSIGNED"] == 29 * 29
    for name, cell, pct in rows(out, "name", "cell", "dom_pct"):
        assert cell == name and pct == pytest.approx(49.0, abs=1e-6)


def test_selected_features_only(zones):
    from qgis.core import QgsProcessingFeatureSourceDefinition
    inp = layer([(rect(0, 0, 10, 10), ["a"]), (rect(80, 0, 90, 10), ["b"])])
    QgsProject.instance().addMapLayer(inp)
    try:
        inp.selectByIds([2])
        _, out = run({"INPUT": QgsProcessingFeatureSourceDefinition(inp.id(), True),
                      "OVERLAY": zones, "FIELD": "zona"})
        assert rows(out, "name", "zona") == [("b", "B")]
    finally:
        QgsProject.instance().removeMapLayer(inp.id())


@pytest.mark.parametrize("dest", ["TEMPORARY_OUTPUT", "out.gpkg", "out.shp"])
def test_only_the_real_output_is_registered_for_loading(zones, tmp_path, dest):
    """Regression: parameterAsOutputLayer() registered an extra 'memory:Output layer', which
    the QGIS dialog then reported as 'not correctly generated'."""
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    sink = dest if dest == "TEMPORARY_OUTPUT" else str(tmp_path / dest)
    context = QgsProcessingContext()
    context.setProject(QgsProject.instance())
    res = processing.run(ALG, {"INPUT": inp, "OVERLAY": zones, "FIELD": "zona",
                               "OUTPUT": QgsProcessingOutputLayerDefinition(
                                   sink, QgsProject.instance())},
                         context=context, feedback=QgsProcessingFeedback())
    to_load = list(context.layersToLoadOnCompletion())
    assert len(to_load) == 1
    out_id = res["OUTPUT"] if isinstance(res["OUTPUT"], str) else res["OUTPUT"].id()
    assert to_load[0] == out_id
    if dest == "out.shp":                       # shapefile still detected through the definition
        names = QgsVectorLayer(out_id, "o", "ogr").fields().names()
        assert all(len(n) <= 10 for n in names)


def test_loaded_output_is_styled_by_status(zones):
    inp = layer([(rect(0, 0, 100, 100), ["p"])])
    _, out = run({"INPUT": inp, "OVERLAY": zones, "FIELD": "zona"}, load=True)
    renderer = out.renderer()
    assert isinstance(renderer, QgsCategorizedSymbolRenderer)
    assert renderer.classAttribute() == "dom_status"
    assert [c.value() for c in renderer.categories()] == list(core.STATUSES)


@pytest.mark.parametrize("code, expected", [
    ("en_US", ["assigned", "tie", "no_intersection", "no_geometry"]),
    ("es", ["assigned", "tie", "no_intersection", "no_geometry"]),
    ("pt_BR", ["atribuido", "empate", "sem_intersecao", "sem_geometria"]),
    ("pt_PT", ["atribuido", "empate", "sem_intersecao", "sem_geometria"])])
def test_status_values_follow_interface_language(zones, code, expected):
    set_ui_locale(code)
    inp = layer([(rect(0, 0, 100, 100), ["assigned"]), (rect(20, 0, 120, 100), ["tie"]),
                 (rect(200, 0, 300, 100), ["none"]), (None, ["empty"])])
    zones2 = layer([(rect(0, 0, 70, 100), ["A"]), (rect(70, 0, 170, 100), ["B"])], "zona:string")
    _, out = run({"INPUT": inp, "OVERLAY": zones2, "FIELD": "zona"}, load=True)
    assert [s for (s,) in rows(out, "dom_status")] == expected
    assert [c.value() for c in out.renderer().categories()] == expected


def test_cancel_stops_without_error(zones):
    inp = layer([(rect(0, 0, 10, 10), ["p"])])
    feedback = QgsProcessingFeedback()
    feedback.cancel()
    from dominant_overlap_join.overlay import DominantOverlap
    join = DominantOverlap(inp, zones, "zona", QgsProject.instance().transformContext(), "")
    assert join.prepare(feedback) is False and not join.geometries


def test_translations_compile_and_load():
    from qgis.PyQt.QtCore import QCoreApplication, QTranslator
    folder = os.path.join(ROOT, "dominant_overlap_join", "i18n")
    for code, word in (("pt_BR", "sobreposição"), ("es", "superposición")):
        path = os.path.join(folder, f"dominant_overlap_join_{code}.qm")
        if not os.path.exists(path):
            pytest.skip("translations not compiled (python scripts/build_translations.py)")
        translator = QTranslator()
        assert translator.load(path)
        QCoreApplication.installTranslator(translator)
        try:
            assert word in PROVIDER.algorithms()[0].createInstance().tr(
                "Overlay layer (provides the attribute)").lower()
        finally:
            QCoreApplication.removeTranslator(translator)


def _is_null(value):
    return value is None or (hasattr(value, "isNull") and value.isNull()) or str(value) == "NULL"
