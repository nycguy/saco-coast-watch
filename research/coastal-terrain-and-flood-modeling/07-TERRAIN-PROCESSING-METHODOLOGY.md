# Terrain processing methodology

## Source preservation

Raw source files remain in `original/` with source URLs and SHA-256 hashes.
The 2020 USGS product is a bounded remote COG crop. NOAA 2022 topobathy tiles
remain individual 1 m sources. No source was resampled in place.

## Derived terrain

`scripts/build_terrain_products.py` creates a 10 m research mosaic over
EPSG:6348 x=385000–395000 and y=4810000–4820000:

- NOAA 2022 topobathy values are used where the 2022 tiles contain valid data.
- USGS 2020 values fill cells where the NOAA surface is unavailable.
- `terrain_source_10m.tif` records the source code for each cell.
- The unconditioned and connectivity surfaces are currently identical.
- No pits, dunes, road embankments, seawalls or channels are filled or
  breached automatically.

This is a source-preserving research mosaic, not a final seamless DEM. The
seam between products is an explicit uncertainty and not a hidden correction.

## Derivatives still required

Slope, aspect, hillshade, local-relative-elevation, cellwise vertical
uncertainty and acquisition-date layers should be derived only after the
source-specific accuracy metadata and vertical reference are reconciled.
The current scripts preserve the main surface and provenance; they do not
invent an accuracy number from generic LiDAR class labels.
