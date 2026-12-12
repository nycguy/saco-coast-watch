# Hydraulic connectivity methodology

## Implemented prototype

`scripts/connectivity.py` implements two deterministic algorithms:

1. A four- or eight-neighbor connected inundation flood fill. It starts from
   an explicit water seed and traverses only valid cells at or below a stated
   static water level.
2. A minimax path threshold. For each cell, it records the lowest hypothetical
   water surface whose path from a seed can cross the minimum required saddle
   elevation.

This is more informative than a bathtub mask because a low cell behind a
higher saddle remains disconnected until the hypothetical water surface rises
to that saddle. `disconnected_low_areas` keeps low but unconnected terrain
separate.

## Actual Saco Bay run

The 10 m surface uses NOAA 2022 topobathy cells as the water-source seed where
the source cell is at or below -1.0 m NAVD88. USGS 2020 land cells fill gaps.
Five local NAVD88 scenario values were run: 0.0, 0.5, 1.0, 1.5 and 2.0 m.
The 0.0 m result contains 27.3171 km2 of connected land cells at the 10 m
grid; the 2.0 m result contains 29.8344 km2. These are bounded model cell
areas, not surveyed flood extents.

## Explicit limitations

- Static water surface only; no arrival, recession, velocity or duration.
- Four-neighbor connectivity is a sensitivity choice, not a physical law.
- No wave setup, runup, overtopping, rainfall, river discharge or drainage.
- Culverts, bridges and tide gates are not represented.
- Seawalls and dunes are represented only through the terrain cells present.
- Topobathy and terrestrial data have different acquisition histories.
- The water-seed rule is a source-qualified heuristic, not a shoreline product.
- Cells below NAVD88 zero are not automatically land flooding; land/water source
  masks are kept separate.

The next research gate is alternative seed masks, four/eight-neighbor and
resolution sensitivity, explicit barriers, and comparison with at least two
independent historical events.
