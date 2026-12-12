# Phase III Geospatial Publication Contract

## Product classes

| Product | Format | Publication rule |
|---|---|---|
| AOI and evidence vectors | GeoJSON or simplified vector tile | Include CRS, source, version and provisional status |
| Full terrain | COG or bounded download | Never deliver raw 1 m terrain to every visitor |
| Road profiles | Compact JSON plus GeoJSON low points | Include native units, feet display conversion and vertical reference |
| First-connected threshold | Quantized raster or tiled product | Preserve NoData and unknown cells; document six-inch index contract |
| Scenario layers | Bounded COG/tiles | Include scenario level, datum, terrain date and static disclaimer |
| Historical evidence | GeoJSON plus source manifest | Preserve evidence timestamp, precision and verification status |

## Integrity

Every published artifact requires a version, source manifest, acquisition or processing date, SHA-256 checksum and scientific status. Missing data must remain NoData or `unknown`; it must not become dry land. Compact derivatives may be published to the research branch, while large raw archives remain outside Git history.

## Campaign IV integration

Campaign IV may consume the AOI GeoJSON, road-profile JSON, low-point GeoJSON, first-connected index raster and scenario metadata after it implements the scientific labels. A client must show feet as the primary display unit while exposing the underlying NAVD88 or native source reference. Static connected areas cannot be labeled forecast, closure, confirmed property flooding or source-causation results.

## Recommended delivery sequence

1. Ship metadata and small vectors.
2. Add on-demand terrain tiles only after coverage masks are exposed.
3. Add scenario products with explicit hypothetical labels.
4. Add dynamic outputs only after model validation gates pass.
