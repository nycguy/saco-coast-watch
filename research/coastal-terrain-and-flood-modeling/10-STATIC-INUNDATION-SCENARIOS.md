# Static inundation scenarios

The scenarios are explicitly hypothetical local NAVD88 surfaces. They are not
derived from Portland's 12/13/14 ft MLLW thresholds and are not operational
forecasts.

| Local water surface, m NAVD88 | Connected land area, km2 | Disconnected low land cells | Maximum connected land depth, m |
|---:|---:|---:|---:|
| 0.0 | 27.3171 | 7,376 | 1.60 |
| 0.5 | 27.7150 | 8,300 | 2.10 |
| 1.0 | 28.2574 | 6,024 | 2.60 |
| 1.5 | 28.7581 | 8,960 | 3.10 |
| 2.0 | 29.8344 | 12,718 | 3.60 |

Files are in `processed/scenarios/` and include connected masks,
disconnected-low masks, static land depth rasters and the per-cell minimax
threshold surface. The summary is reproducible from
`scripts/run_static_scenarios.py`.

These results should be read as terrain-connectivity experiments. Intersecting
a building footprint or road line with a raster would indicate modeled
terrain exposure only. It would not confirm structure flooding, road closure,
access loss or a forecasted flood depth.

## Saco Pilot 01 Phase II scenarios

Pilot 01 adds native 1 m ocean-only, river-only and combined connectivity
outputs. Fifteen exact six-inch water-level increments span 0.0000 through
2.1336 m NAVD88. The primary-AOI summary is in
`processed/connectivity-pilot01/scenario-summary-six-inch.csv`.

At 0.0000 m NAVD88, the combined connected land result is 5,011 m². At
2.1336 m NAVD88, it is 117,261 m², with 17,912 m² of low land remaining
disconnected in the static terrain test. These values are not a forecast and
do not represent confirmed road or property impacts.
