# CHANGELOG

The format is based on [Keep a Changelog](https://keepachangelog.com/) and this project
follows [Semantic Versioning](https://semver.org/).

<!--

Unreleased

## version_tag - YYYY-MM-DD

### Added

### Changed

### Removed

-->

## Unreleased

### Changed

- `dom_status` values in English (`assigned`, `tie`, `no_intersection`, `no_geometry`); in
  Portuguese (`atribuido`, `empate`, `sem_intersecao`, `sem_geometria`) when the QGIS
  interface is in Portuguese. The output style follows the same values.

## 0.1.0 - 2026-12-04

- Initial release.
- *Dominant overlap join* Processing algorithm (also in the Vector menu and the toolbar):
  copies the input polygons and adds the value of a field of the overlay polygon with the
  largest intersection, the percentage it covers (`dom_pct`) and a status (`dom_status`:
  `atribuido`, `empate`, `sem_intersecao`, `sem_geometria`).
- No minimum coverage; warning in the log when the winner covers less than half of an
  assigned feature.
- Configurable tie tolerance in percentage points of the input area (default 0.001), never
  exact floating-point equality.
- Areas follow the project's measurement settings (ellipsoidal or planar) and are never
  compared in square degrees; overlay reprojected to the input CRS.
- Geometries validated before anything is written: invalid features listed by layer and id;
  nothing repaired; source layers never modified.
- Spatial index and prepared geometries.
- Field type of the transferred value preserved; NULL kept; field names that never overwrite
  input fields and fit the output format (10 characters for shapefiles).
- Output coloured by status when loaded.
- Interface in English, Brazilian Portuguese and Spanish.
