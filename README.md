# Dominant Overlap Join

[![CI](https://github.com/marcellobenigno/dominant-overlap-join/actions/workflows/ci.yml/badge.svg)](https://github.com/marcellobenigno/dominant-overlap-join/actions/workflows/ci.yml)
![QGIS](https://img.shields.io/badge/QGIS-%E2%89%A5%203.28-589632)
![License](https://img.shields.io/badge/license-GPL--2.0--or--later-blue)

**Transfer to each polygon the attribute of the overlay polygon that covers the largest part
of it ("Interseção Dominante").**

📖 **Documentation:** https://marcellobenigno.github.io/dominant-overlap-join/ (English and
Portuguese)

![Synthetic parcels coloured by the zoning zone that covers most of each one](https://marcellobenigno.github.io/dominant-overlap-join/assets/img/hero.png)

A QGIS Processing plugin. For each feature of an **input** polygon layer, it finds the feature
of an **overlay** polygon layer with the **largest intersection area** and copies one of its
fields to a new layer, together with the percentage of the input polygon that the winner
covers and a status.

Typical uses: zoning or land use for each parcel, census tract for each property, watershed
for each farm, municipality for each polygon that crosses borders.

## Output

The output keeps the geometry and all attributes of the input layer and adds:

| Field | Content |
|---|---|
| *transferred value* (named after the overlay field, or as chosen) | Value of the winner, with the **same type** as the overlay field. Empty unless the status is `assigned`. A NULL in the winner stays NULL. |
| `dom_pct` | Percentage of the input polygon covered by the winner (0–100). Empty unless `assigned`. |
| `dom_status` | `assigned`, `tie`, `no_intersection` or `no_geometry` (see below). |

| `dom_status` | When |
|---|---|
| `assigned` | One overlay polygon has the largest intersection. |
| `tie` | Two or more overlay polygons tie for the largest intersection (within the tie tolerance). No value is transferred. |
| `no_intersection` | No intersection with positive area (no overlap, or polygons that only touch). |
| `no_geometry` | The input feature has no geometry, or an empty one. |

> **There is no minimum coverage.** The largest intersection wins even when it is small: if
> the best overlay polygon covers 15 % and the second 10 %, the first one wins with
> `dom_pct = 15`. Use `dom_pct` to find these cases (e.g. filter `"dom_pct" < 50`); the log
> also says how many assigned features are covered less than 50 %.

The status values are in English, or in Portuguese (`atribuido`, `empate`, `sem_intersecao`,
`sem_geometria`) when the QGIS interface is in Portuguese (*Settings → Options → General*).

When loaded into the project, the output is coloured by status.

## Installation

*Plugins → Manage and Install Plugins*, search for **Dominant Overlap Join**, or *Install from
ZIP* with a file from the
[releases](https://github.com/marcellobenigno/dominant-overlap-join/releases).
No extra Python library is needed: only QGIS (≥ 3.28, Qt5 or Qt6).

For development, `make deploy` copies the `dominant_overlap_join` folder into the default
QGIS profile (macOS and Linux; `QGIS_PLUGINS=...` to change the destination). Restart QGIS or
use the *Plugin Reloader* plugin, then enable it in the plugin manager.

## Usage

1. *Vector → Dominant Overlap Join → Dominant overlap join…*, the toolbar button, or the
   Processing Toolbox (`Ctrl+Alt+T`) → **Dominant Overlap Join**.
2. Choose the **input layer** (its features are copied) and the **overlay layer** (it provides
   the attribute); only polygon layers are listed. *Selected features only* works for both.
3. Choose the **overlay field** to transfer, and optionally a different name for the new
   field.
4. Keep the **tie tolerance** at its default unless you want near-equal areas to count as a
   tie (see below).
5. Choose the **output**: temporary layer, or a file (GeoPackage, shapefile...), with *Open
   output file after running*.
6. *Run*. The work runs in the background with progress and *Cancel*; the *Log* tab ends
   with the summary (assigned, ties, without intersection, without geometry).

From Python, in models and in batch mode:

```python
import processing
processing.run("dominant_overlap:join", {
    "INPUT": "C:/data/parcels.gpkg|layername=parcels",
    "OVERLAY": "C:/data/zoning.gpkg|layername=zoning",
    "FIELD": "zone",
    "TIE_TOLERANCE": 0.001,
    "FIELD_NAME": "",                     # empty: same name as the overlay field
    "OUTPUT": "C:/data/parcels_zone.gpkg"})
# also returns the counts: ASSIGNED, TIES, NO_INTERSECTION, NO_GEOMETRY
```

## How it works

### Areas and CRS

* Intersections are computed in the CRS of the **input** layer: the overlay geometries are
  reprojected into it (with the project's datum transformations). The output keeps the
  input geometries and CRS unchanged.
* Areas are measured with `QgsDistanceArea` and follow the measurement settings of the
  project (*Project → Properties → General → Measurements*), like the `$area` expression:
  * **project with an ellipsoid** → ellipsoidal areas on it, whatever the CRS of the layers;
  * **project with "None / Planimetric"** (or a project without a CRS: QGIS then reports no
    ellipsoid):
    * projected input CRS → planar areas in its units (m², ft²);
    * geographic input CRS (degrees) → ellipsoidal areas on the ellipsoid of that CRS
      (WGS 84 if unknown): square degrees are never compared.
  * neither layer has a CRS → planar areas in the (same, unknown) units of both layers, with
    a warning. If only one of them has a CRS, the run is refused.

  The method used is written in the log. Only ratios of areas of the same input feature are
  used (coverage and winner), so the choice barely changes results; it matters for layers in
  degrees, where planar areas would be distorted.

### Winner and ties

For an input polygon of area *A*, with intersections *a₁ ≥ a₂ ≥ …*:

* **tolerance** *t* = (tie tolerance / 100) × *A*, plus 10⁻¹² × *A* that is always added, so
  areas are never compared for exact floating-point equality (even with tolerance 0);
* intersections with area ≤ *t* are rounding slivers (e.g. polygons that only share a border)
  and are ignored → if nothing is left: `no_intersection`;
* *a₁ − a₂ ≤ t* → `tie`;
* otherwise → `assigned`, with `dom_pct` = 100 × *a₁* / *A*.

The **tie tolerance** is in **percentage points of the input polygon's area**, so it does not
depend on units or feature size. The default, **0.001** (1 part in 100 000 of the area,
0.1 m² for a 1 ha parcel), absorbs rounding and the tiny differences an ellipsoid introduces
between two halves that are exactly symmetric in a projected CRS (≈ 10⁻⁷ of the area for a
100 m parcel in UTM). Raise it (e.g. to 1) to treat intersections within 1 % of the area of
each other as a tie.

### Validation

Before anything is written, both layers are checked feature by feature (GEOS validity, the
same test as *Check Validity*):

* **invalid** geometries (self-intersections, ring problems...) or non-polygon geometries in
  either layer → the run stops and the message lists, for each layer, the ids (`$id`, the
  `fid` in a GeoPackage) of the problem features with the reason; nothing is written and
  nothing is repaired. Use *Fix Geometries* yourself if appropriate;
* input features with **no geometry or an empty one** → copied with status `no_geometry`;
* overlay features with no geometry → ignored (counted in the log);
* **multipart** features are handled as a whole (their parts are added up).

This check ignores the Processing setting *Invalid features filtering*: invalid features are
never silently skipped.

### Field names

New field names never overwrite input fields: on a clash a suffix is added (`zona` →
`zona_1`), compared case-insensitively. For shapefiles names are cut to 10 characters, made
ASCII and compared with the input names as the shapefile will truncate them. A renamed field
is reported in the log.

### Performance

The overlay layer is reprojected once and kept in memory with a spatial index (`QgsSpatialIndex`);
each input polygon is only compared with the overlay polygons whose bounding boxes intersect
it, using a prepared geometry. Memory use grows with the size of the overlay layer.

## Limitations

* The overlay layer is loaded in memory (geometries and the chosen field).
* Areas are measured after reprojection to the input CRS; overlay polygons that cannot be
  transformed (coordinates outside the CRS area of use) stop the run with their ids.
* Overlapping polygons within the overlay layer are each measured on their own (no
  dissolve): if two overlay polygons with the same value both cover the input, they compete
  with each other rather than being summed.
* Curved geometries are handled as QGIS segmentizes them for GEOS.

## Development

| Task | Command |
|---|---|
| Core tests (no QGIS) | `make test` |
| All tests in a headless QGIS | `make test-qgis PYTHON=<QGIS Python>` (macOS: `/Applications/QGIS.app/Contents/MacOS/python`, with `pytest` installed) |
| Lint | `make lint` |
| Compile translations | `python scripts/build_translations.py` (needs Qt `lrelease`, or `LRELEASE=<path>`) |
| Plugin ZIP | `python scripts/make_zip.py` |
| Documentation figures | `QT_QPA_PLATFORM=offscreen <QGIS Python> scripts/build_docs_figures.py` |
| Documentation site | `python scripts/build_docs.py` (needs Pygments) into `docs/`, a worktree of the `gh-pages` branch: `git worktree add docs gh-pages` |
| Release | bump `version=` in `metadata.txt` and `CHANGELOG.md`, commit, push a tag `X.Y.Z`: the workflow publishes on GitHub and plugins.qgis.org |

Code layout:

| File | Content |
|---|---|
| `core.py` | Winner/tie rule and field names, pure Python (tested without QGIS) |
| `overlay.py` | Validation, area measurement, CRS, spatial index, intersection loop |
| `algorithm.py` | Processing algorithm: parameters, output fields, summary, style |
| `provider.py`, `dominant_overlap_join.py` | Processing provider; menu, toolbar and translations |
| `compat.py` | Enum aliases for QGIS 3.28 – 4 (Qt5 / Qt6) |

Interface in English, Brazilian Portuguese and Spanish (`translations/*.json`).

## License

GPL-2.0-or-later. © Marcello Benigno Borges de Barros Filho.
