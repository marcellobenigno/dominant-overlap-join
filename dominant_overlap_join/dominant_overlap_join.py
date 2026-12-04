# -*- coding: utf-8 -*-
import os

from qgis.PyQt.QtCore import QCoreApplication, QLocale, QTranslator
from qgis.core import QgsApplication, QgsSettings

from .compat import tr
from .provider import DominantOverlapProvider

MENU = "Dominant Overlap Join"
ALGORITHM = "dominant_overlap:join"


def _locale():
    s = QgsSettings()
    loc = ""
    if s.value("locale/overrideFlag", False, type=bool):
        loc = s.value("locale/userLocale", "") or ""
    return loc or QLocale().name()          # e.g. 'pt_BR'


class DominantOverlapPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.provider = None
        self.translator = None
        self.action = None
        self._load_translation()

    def _load_translation(self):
        loc = _locale()
        folder = os.path.join(os.path.dirname(__file__), "i18n")
        candidates = [loc, loc[:2]] + (["pt_BR"] if loc.startswith("pt") else [])
        for code in candidates:
            path = os.path.join(folder, f"dominant_overlap_join_{code}.qm")
            if os.path.exists(path):
                self.translator = QTranslator()
                if self.translator.load(path):
                    QCoreApplication.installTranslator(self.translator)
                break

    def initProcessing(self):
        self.provider = DominantOverlapProvider()
        QgsApplication.processingRegistry().addProvider(self.provider)

    def initGui(self):
        self.initProcessing()
        if self.iface is None:
            return
        try:
            from qgis.PyQt.QtGui import QAction         # Qt6
        except ImportError:
            from qgis.PyQt.QtWidgets import QAction     # Qt5
        from .algorithm import icon
        self.action = QAction(icon(), tr("Dominant overlap join…"), self.iface.mainWindow())
        self.action.setToolTip(tr("Transfer the attribute of the overlay polygon with the "
                                  "largest intersection"))
        self.action.setObjectName("dominant_overlap_join_action")
        self.action.triggered.connect(self.open_dialog)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToVectorMenu(MENU, self.action)

    def open_dialog(self):
        """The Processing dialog of the algorithm (runs in the background, with progress
        and cancel)."""
        import processing
        processing.execAlgorithmDialog(ALGORITHM, {})

    def unload(self):
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.iface.removePluginVectorMenu(MENU, self.action)
            self.action = None
        if self.provider:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
        if self.translator:
            QCoreApplication.removeTranslator(self.translator)
