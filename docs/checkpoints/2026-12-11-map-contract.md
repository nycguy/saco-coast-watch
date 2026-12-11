# Coastal Map Layer Contract Checkpoint — 2026-12-11

## Package

WP6 — source and geometry validation for coastal map context.

## Recovered evidence

The research branch retained successful read-only metadata for the Maine
Geological Survey Beach Mapping ArcGIS service and a Saco Bay subset, plus
USGS 3DEP product metadata. The MGS subset contains historical beach-mapping
curves with proxy types and survey dates. Maine erosion PDFs were not
retrievable in that evidence and are not treated as available. 3DEP metadata
does not by itself validate tile CRS, vertical datum or terrain calibration.

## Selected design

`scripts/build_map_layers.py` is a fail-closed GeoJSON contract gate. It
requires an HTTPS source, explicit source role and rights status, EPSG:4326
coordinates, finite Southern Maine geometry, unique features and bounded
feature/vertex/byte budgets. It preserves distinct roles for historical
shoreline proxy, official warning polygon, modeled hazard area and observed
impact. It rejects properties that imply unsupported hazard precision such as
flood depth, runup, breaking-wave height or exposure scores.

## Scientific and product boundary

Historical shoreline curves are displayed only as dated proxy geometry; they
are not the current shoreline, erosion rate, water surface, beach slope or
inundation forecast. An official warning polygon is not a modeled hazard area,
and an observed impact is not a forecast. No map overlay is activated until
source terms, CRS/vertical reference and lazy-load budgets pass independently.

## Acceptance evidence

- `tests/test_build_map_layers.py`: 6 deterministic tests covering roles,
  CRS, scope, duplicate features, unsupported hazard precision, rights and
  feature/vertex/byte budgets, plus missing and malformed files.
- No map source was copied into the production publication and no mapping
  dependency or recurring cost was added.

## Next executable task

Add an optional reader/UI summary for validated layer metadata, keeping the
existing map useful when optional layers are unavailable. Test lazy loading,
keyboard disclosure, mobile containment and explicit distinction among layer
roles before considering WP6 complete.
