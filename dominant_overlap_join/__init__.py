# -*- coding: utf-8 -*-
def classFactory(iface):
    from .dominant_overlap_join import DominantOverlapPlugin
    return DominantOverlapPlugin(iface)
