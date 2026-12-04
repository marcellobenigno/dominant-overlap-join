# -*- coding: utf-8 -*-
from qgis.core import QgsProcessingProvider

from .algorithm import DominantOverlapJoin, icon
from .compat import tr


class DominantOverlapProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(DominantOverlapJoin())

    def id(self):
        return "dominant_overlap"

    def name(self):
        return "Dominant Overlap Join"

    def longName(self):
        return tr("Dominant Overlap Join — attribute of the overlay polygon with the largest "
                  "intersection")

    def icon(self):
        return icon()
