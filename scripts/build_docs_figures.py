"""
Builds the figures of the documentation site (docs/assets/img) with the plugin itself, inside
a headless QGIS: synthetic zoning and parcels, the result of the algorithm, and screenshots of
the algorithm dialog in English and Portuguese.

    QT_QPA_PLATFORM=offscreen <QGIS python> scripts/build_docs_figures.py

The data is synthetic (Voronoi zoning and blocks of parcels in SIRGAS 2000 / UTM 25S), so the
figures can be rebuilt anywhere. Images are painted at 2x for sharp screens.
"""
import os
import random
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "docs", "assets", "img")

from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsMapSettings,  # noqa: E402
                       QgsMapRendererParallelJob, QgsCoordinateReferenceSystem, QgsFeature,
                       QgsGeometry, QgsPointXY, QgsRectangle, QgsProcessingContext,
                       QgsProcessingFeedback, QgsFillSymbol, QgsSingleSymbolRenderer,
                       QgsCategorizedSymbolRenderer, QgsRendererCategory, QgsPalLayerSettings,
                       QgsTextFormat, QgsTextBufferSettings, QgsVectorLayerSimpleLabeling,
                       QgsSettings)
from qgis.PyQt.QtCore import QSize, Qt, QCoreApplication, QRectF, QTranslator  # noqa: E402
from qgis.PyQt.QtGui import QColor, QImage, QPainter, QFont  # noqa: E402

from qgis.testing.mocked import get_iface  # noqa: E402

APP = QgsApplication([], True)
APP.initQgis()
IFACE = get_iface()                           # before the provider: start_app() resets things
for p in ("/usr/share/qgis/python/plugins",
          os.path.join(QgsApplication.pkgDataPath(), "python", "plugins")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.append(p)
from processing.core.Processing import Processing  # noqa: E402
import processing  # noqa: E402

Processing.initialize()
from dominant_overlap_join.provider import DominantOverlapProvider  # noqa: E402

PROVIDER = DominantOverlapProvider()          # keep a reference, or Python deletes it
QgsApplication.processingRegistry().addProvider(PROVIDER)
CRS = "EPSG:31985"                            # SIRGAS 2000 / UTM 25S (João Pessoa)
X0, Y0 = 292000, 9213000
BACKGROUND = QColor("#f4f1ea")
ZONES = (("ZR1", "#8fd18a"), ("ZR2", "#c7e9a0"), ("ZC", "#f7b267"), ("ZEIS", "#f4845f"),
         ("ZI", "#a3b8e8"), ("ZPA", "#5fb49c"))
LABELS = {"en": ("Input + overlay", "Result"), "pt": ("Entrada + sobreposição", "Resultado")}


# ---- synthetic data ----------------------------------------------------------------------
def memory(geom, fields, name, feats):
    lyr = QgsVectorLayer(f"{geom}?crs={CRS}" + "".join(f"&field={f}" for f in fields), name,
                         "memory")
    out = []
    for g, attrs in feats:
        f = QgsFeature(lyr.fields())
        f.setGeometry(g)
        f.setAttributes(attrs)
        out.append(f)
    lyr.dataProvider().addFeatures(out)
    lyr.updateExtents()
    return lyr


def zoning(name="zoning", field="zone"):
    """Voronoi zones over a 1000 x 700 m box, zone names cycling through ZONES."""
    rnd = random.Random(7)
    box = QgsRectangle(X0, Y0, X0 + 995, Y0 + 700)
    seeds = [QgsPointXY(X0 + rnd.uniform(40, 960), Y0 + rnd.uniform(40, 660)) for _ in range(11)]
    cells = QgsGeometry.fromMultiPointXY(seeds).voronoiDiagram(QgsGeometry.fromRect(box))
    clip = QgsGeometry.fromRect(box)
    feats = []
    for i, cell in enumerate(cells.asGeometryCollection()):
        feats.append((cell.intersection(clip), [ZONES[i % len(ZONES)][0]]))
    return memory("Polygon", [f"{field}:string"], name, feats)


def parcels(name="parcels"):
    """Blocks of 3 x 2 lots with 14 m streets; the right column is outside the zoning."""
    feats, n = [], 0
    for bx in range(9):
        for by in range(7):
            if bx == 8 and by > 2:
                continue
            x, y = X0 + 8 + bx * 124, Y0 + 8 + by * 99
            for i in range(3):
                for j in range(2):
                    n += 1
                    lx, ly = x + i * 36.7, y + j * 42.5
                    feats.append((QgsGeometry.fromRect(QgsRectangle(lx, ly, lx + 36.7, ly + 42.5)),
                                  [f"L{n:03d}"]))
    return memory("Polygon", ["lot:string"], name, feats)


def run_join(inp, zones):
    context = QgsProcessingContext()
    context.setProject(QgsProject.instance())
    res = processing.run("dominant_overlap:join", {
        "INPUT": inp, "OVERLAY": zones, "FIELD": "zone", "OUTPUT": "TEMPORARY_OUTPUT"},
        context=context, feedback=QgsProcessingFeedback())
    return res["OUTPUT"].clone(), res


# ---- styles --------------------------------------------------------------------------------
def fill(color, outline="#3b3f45", width="0.25", style="solid", alpha=255):
    c = QColor(color)
    c.setAlpha(alpha)
    return QgsFillSymbol.createSimple({"color": c.name(QColor.HexArgb) if alpha < 255 else color,
                                       "outline_color": outline, "outline_width": width,
                                       "style": style})


def by_zone(layer, field, alpha=255, outline="#3b3f45", width="0.25"):
    cats = [QgsRendererCategory(z, fill(c, outline, width, alpha=alpha), z) for z, c in ZONES]
    cats.append(QgsRendererCategory(None, fill("#d9d6cf", outline, width), "—"))
    layer.setRenderer(QgsCategorizedSymbolRenderer(field, cats))
    return layer


def outline_only(layer, color="#3b3f45", width="0.35", dash=False):
    sym = fill("#000000", color, width, style="no")
    if dash:
        sym.symbolLayer(0).setStrokeStyle(Qt.PenStyle.DashLine)
    layer.setRenderer(QgsSingleSymbolRenderer(sym))
    return layer


def label(layer, field, size=13):
    s = QgsPalLayerSettings()
    s.fieldName = field
    fmt = QgsTextFormat()
    font = QFont()
    font.setBold(True)
    fmt.setFont(font)
    fmt.setSize(size)
    fmt.setColor(QColor("#1f2328"))
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(1.2)
    buf.setColor(QColor(255, 255, 255, 230))
    fmt.setBuffer(buf)
    s.setFormat(fmt)
    try:
        from qgis.core import Qgis
        s.placement = Qgis.LabelPlacement.OverPoint           # centroid of each zone
    except AttributeError:
        s.placement = QgsPalLayerSettings.OverPoint
    layer.setLabeling(QgsVectorLayerSimpleLabeling(s))
    layer.setLabelsEnabled(True)
    return layer


def render(layers, extent, path, size=(1200, 860), zoom=2, chip=None):
    ms = QgsMapSettings()
    ms.setLayers(layers)
    ms.setDestinationCrs(QgsCoordinateReferenceSystem(CRS))
    ms.setExtent(extent)
    ms.setOutputSize(QSize(size[0] * zoom, size[1] * zoom))
    ms.setOutputDpi(110 * zoom)
    ms.setBackgroundColor(BACKGROUND)
    ms.setFlag(QgsMapSettings.Antialiasing, True)
    job = QgsMapRendererParallelJob(ms)
    job.start()
    job.waitForFinished()
    img = job.renderedImage()
    if chip:
        _chip(img, chip, zoom)
    if path:
        img.save(path)
        print("written", os.path.relpath(path, ROOT))
    return img


def _chip(img, text, zoom):
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    f = QFont()
    f.setPixelSize(17 * zoom)
    f.setBold(True)
    p.setFont(f)
    w = p.fontMetrics().horizontalAdvance(text) + 32 * zoom
    rect = QRectF(18 * zoom, 18 * zoom, w, 36 * zoom)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(255, 255, 255, 235))
    p.drawRoundedRect(rect, 18 * zoom, 18 * zoom)
    p.setPen(QColor("#1f2328"))
    p.drawText(rect, int(Qt.AlignCenter), text)
    p.end()


def side_by_side(images, path, gap=16):
    w = sum(i.width() for i in images) + gap * (len(images) - 1)
    out = QImage(w, max(i.height() for i in images), QImage.Format_ARGB32)
    out.fill(QColor("#ffffff"))
    p = QPainter(out)
    x = 0
    for img in images:
        p.drawImage(x, 0, img)
        x += img.width() + gap
    p.end()
    out.save(path)
    print("written", os.path.relpath(path, ROOT))


def maps():
    extent = QgsRectangle(X0 - 30, Y0 - 30, X0 + 1160, Y0 + 730)
    zones, lots = zoning(), parcels()
    result, res = run_join(lots, zones)
    print("counts:", {k: res[k] for k in ("ASSIGNED", "TIES", "NO_INTERSECTION")})
    # hero: result coloured by the transferred zone, zone borders dashed, small shares hatched
    zone_lines = outline_only(zoning(), "#1f2328", "0.6", dash=True)
    small = result.clone()
    small.setSubsetString('"dom_pct" < 60')
    hatch = fill("#1f2328", "#c0392b", "0.55", style="b_diagonal")
    small.setRenderer(QgsSingleSymbolRenderer(hatch))
    colored = by_zone(result.clone(), "zone")
    names = label(outline_only(zoning(), "#000000", "0"), "zone", 20)
    hero_layers = [names, zone_lines, small, colored]
    render(hero_layers, extent, os.path.join(OUT, "hero.png"), size=(1200, 766))
    for lang, (left_t, right_t) in LABELS.items():
        left = render([outline_only(parcels(), "#1f2328", "0.3"),
                       label(by_zone(zoning(), "zone", alpha=200, outline="#ffffff",
                                     width="0.8"), "zone", 17)],
                      extent, None, size=(800, 511), chip=left_t)
        right = render(hero_layers, extent, None, size=(800, 511), chip=right_t)
        side_by_side([left, right], os.path.join(OUT, f"before_after_{lang}.png"))
    return res


# ---- dialog screenshots -------------------------------------------------------------------
def dialogs():
    import processing.tools.general as general
    general.iface = IFACE
    folder = os.path.join(ROOT, "dominant_overlap_join", "i18n")
    for lang, names in (("en", ("parcels", "zoning", "zone")),
                        ("pt", ("lotes", "zoneamento", "zona"))):
        translator = None
        if lang == "pt":
            translator = QTranslator()
            translator.load(os.path.join(folder, "dominant_overlap_join_pt_BR.qm"))
            QCoreApplication.installTranslator(translator)
            qgis_qm = os.path.join(QgsApplication.i18nPath(), "qgis_pt_BR.qm")
            qgis_tr = QTranslator()
            if qgis_tr.load(qgis_qm):
                QCoreApplication.installTranslator(qgis_tr)
        project = QgsProject.instance()
        project.clear()
        lots, zones = parcels(names[0]), zoning(names[1], names[2])
        project.addMapLayers([lots, zones])
        dlg = processing.createAlgorithmDialog("dominant_overlap:join", {
            "INPUT": lots.id(), "OVERLAY": zones.id(), "FIELD": names[2]})
        dlg.resize(900, 800)
        dlg.show()
        QCoreApplication.processEvents()
        img = _grab(dlg, 2)
        _framed(img, dlg.windowTitle(), 2).save(os.path.join(OUT, f"dialog_{lang}.png"))
        print("written", f"docs/assets/img/dialog_{lang}.png")
        dlg.close()
        if translator:
            QCoreApplication.removeTranslator(translator)
            if qgis_tr:
                QCoreApplication.removeTranslator(qgis_tr)


def _grab(widget, zoom):
    img = QImage(widget.width() * zoom, widget.height() * zoom, QImage.Format_ARGB32)
    img.fill(QColor("#f3f3f4"))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    p.scale(zoom, zoom)
    widget.render(p)
    p.end()
    return img


def _framed(img, title, zoom):
    """Window frame with traffic lights and the dialog title."""
    bar = 32 * zoom
    out = QImage(img.width(), img.height() + bar, QImage.Format_ARGB32)
    out.fill(QColor("#f3f3f4"))
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing)
    p.fillRect(0, 0, img.width(), bar, QColor("#dedee2"))
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        p.setBrush(QColor(c))
        p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF((14 + 20 * i) * zoom, 10 * zoom, 12 * zoom, 12 * zoom))
    f = QFont()
    f.setPixelSize(13 * zoom)
    p.setFont(f)
    p.setPen(QColor("#4a4f57"))
    p.drawText(QRectF(0, 0, img.width(), bar), int(Qt.AlignCenter), title)
    p.drawImage(0, bar, img)
    p.end()
    return out


if __name__ == "__main__":
    QgsSettings().setValue("locale/overrideFlag", False)
    os.makedirs(OUT, exist_ok=True)
    maps()
    dialogs()
    sys.stdout.flush()
    os._exit(0)
