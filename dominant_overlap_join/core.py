# -*- coding: utf-8 -*-
"""
Decision rules and output field names, in pure Python (no QGIS import), so that they can be
tested without QGIS.

Winner rule
-----------
For one input feature of area A and the areas a1 >= a2 >= ... of its intersections with the
overlay features (all measured the same way, see overlay.AreaCalculator):

* tolerance  t = (tie_tolerance / 100) * A + NOISE_FLOOR * A
  i.e. the tie tolerance is given in **percentage points of the input feature's area**, so it
  does not depend on the CRS units, on the ellipsoid or on the size of the feature. A fixed
  relative floor (NOISE_FLOOR) is always added: it absorbs floating point noise even when the
  user sets the tolerance to 0, so areas are never compared for exact equality.
* intersections with area <= t are noise (e.g. polygons that only share a border, whose
  "intersection" is a sliver produced by rounding) and are discarded;
* nothing left            -> NO_INTERSECTION
* a1 - a2 <= t            -> TIE: no value is transferred
* otherwise               -> ASSIGNED: the value of the feature with a1, and its
  coverage 100 * a1 / A (capped at 100).

There is no minimum coverage: 15 % beats 10 %, even though the winner covers only a small
part of the input feature.
"""
import math
import re
import unicodedata
from collections import namedtuple

# Status values written to the output: in English, or in Portuguese when the QGIS interface
# is in Portuguese (status_labels). Fixed codes, not run through the translator.
ASSIGNED = "assigned"
TIE = "tie"
NO_INTERSECTION = "no_intersection"
NO_GEOMETRY = "no_geometry"
STATUSES = (ASSIGNED, TIE, NO_INTERSECTION, NO_GEOMETRY)
PORTUGUESE = {ASSIGNED: "atribuido", TIE: "empate", NO_INTERSECTION: "sem_intersecao",
              NO_GEOMETRY: "sem_geometria"}


def status_labels(locale):
    """{status: value written to the output} for a QGIS locale such as 'pt_BR' or 'en_US':
    Portuguese codes for a Portuguese interface, English codes for any other language."""
    if (locale or "").lower().startswith("pt"):
        return dict(PORTUGUESE)
    return {status: status for status in STATUSES}


# Percentage points of the input area: 0.001 = 1 part in 100 000 of the area (0.1 m² for a
# 1 ha parcel). Absorbs rounding and the tiny differences that an ellipsoid introduces
# between halves that are symmetric in a projected plane (~1e-7 of the area), while any
# difference that matters for a "largest share" decision is still decided.
DEFAULT_TIE_TOLERANCE = 0.001
NOISE_FLOOR = 1e-12                # relative to the input area, always added

Decision = namedtuple("Decision", "status key percent tied")
"""status: one of STATUSES; key: winner key (None unless ASSIGNED); percent: coverage of the
winner in % (None unless ASSIGNED); tied: number of features in the tie (0 unless TIE)."""


def tie_threshold(input_area, tie_tolerance=DEFAULT_TIE_TOLERANCE):
    """Absolute area (same unit as input_area) below which two areas count as equal."""
    return (max(float(tie_tolerance), 0.0) / 100.0 + NOISE_FLOOR) * input_area


def decide(input_area, overlaps, tie_tolerance=DEFAULT_TIE_TOLERANCE):
    """Applies the winner rule.

    input_area -- area of the input feature (> 0)
    overlaps   -- iterable of (key, intersection_area), one item per overlay feature
    """
    if input_area is None or not math.isfinite(input_area) or input_area <= 0:
        return Decision(NO_GEOMETRY, None, None, 0)
    threshold = tie_threshold(input_area, tie_tolerance)
    ranked = sorted(((area, key) for key, area in overlaps
                     if area is not None and math.isfinite(area) and area > threshold),
                    key=lambda item: item[0], reverse=True)
    if not ranked:
        return Decision(NO_INTERSECTION, None, None, 0)
    best_area, best_key = ranked[0]
    tied = sum(1 for area, _ in ranked if best_area - area <= threshold)
    if tied > 1:
        return Decision(TIE, None, None, tied)
    return Decision(ASSIGNED, best_key, min(100.0, 100.0 * best_area / input_area), 0)


# =============================================================================
# Output field names
# =============================================================================
SHAPEFILE_NAME_LIMIT = 10     # dBASE
DEFAULT_NAME_LIMIT = 63       # PostgreSQL; GeoPackage, memory layers and others allow more

PERCENT_FIELD = "dom_pct"
STATUS_FIELD = "dom_status"   # 10 characters: fits a shapefile


def is_shapefile(destination):
    """True when the output destination (path or OGR URI) is an ESRI Shapefile."""
    text = (destination or "").strip().lower()
    path = text.split("|")[0]
    return path.endswith((".shp", ".dbf")) or "esri shapefile" in text


def name_limit(destination):
    return SHAPEFILE_NAME_LIMIT if is_shapefile(destination) else DEFAULT_NAME_LIMIT


def clean_name(name, ascii_only=False):
    """Field name without characters that break formats: for shapefiles only A-Z, 0-9 and _
    (accents removed), otherwise only control characters and quotes are replaced."""
    name = (name or "").strip()
    if ascii_only:
        name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
        name = re.sub(r"[^A-Za-z0-9_]", "_", name)
    else:
        name = re.sub(r"[\x00-\x1f\"'`]", "_", name)
    return name or "value"


def unique_name(base, taken, limit=DEFAULT_NAME_LIMIT, ascii_only=False):
    """A name derived from `base` that fits `limit` characters and does not collide (case
    insensitive, as in GeoPackage, shapefile and most databases) with the names in `taken`,
    compared after they are also cut to `limit` (what a shapefile does to them).
    Collisions get a numeric suffix: zona -> zona_1 -> zona_2..."""
    base = clean_name(base, ascii_only)
    used = {str(t)[:limit].lower() for t in taken}
    candidate = base[:limit]
    i = 1
    while candidate.lower() in used:
        suffix = f"_{i}"
        candidate = base[:max(limit - len(suffix), 1)] + suffix
        i += 1
    return candidate


def output_names(input_names, value_base, destination):
    """Names of the three new fields (value, percent, status), unique among the input field
    names and among themselves, within the name limit of the destination format."""
    limit = name_limit(destination)
    ascii_only = is_shapefile(destination)
    taken = list(input_names)
    names = []
    for base in (value_base, PERCENT_FIELD, STATUS_FIELD):
        name = unique_name(base, taken, limit, ascii_only)
        taken.append(name)
        names.append(name)
    return tuple(names)


def format_ids(ids, limit=30):
    """'1, 2, 3 ... (+N)' for messages: long lists are cut."""
    ids = list(ids)
    text = ", ".join(str(i) for i in ids[:limit])
    return text + (f" … (+{len(ids) - limit})" if len(ids) > limit else "")
