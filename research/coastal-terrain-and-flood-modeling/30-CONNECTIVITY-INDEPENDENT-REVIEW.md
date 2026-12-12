# Phase III Independent Connectivity Review

## Reproduction

`scripts/independent_connectivity_review.py` independently rebuilds the ocean and river seed masks, loads the native terrain and candidate land/water masks, and recomputes the 4-neighbor minimax connected components at 0.5 ft increments from 0 to 7 ft NAVD88. It does not reuse the existing scenario counts as inputs.

The reproduction found 1,602,618 ocean seed cells, 271,134 river seed cells, and no overlapping seed cells. Combined connected land area was reproduced as 5,011 cells at 0 ft, 29,492 cells at 4 ft, 71,391 cells at 5 ft, and 117,261 cells at 7 ft. At 7 ft, 17,912 cells remained low but disconnected.

All three source-specific sequences are monotone under fixed terrain and masks. The machine-readable results are in `processed/connectivity-pilot01/independent-connectivity-review.json` and `.csv`.

## Four-to-five-foot transition

The increase from 29,492 connected cells at 4 ft to 71,391 at 5 ft is 41,899 cells, or approximately 41,899 m² at the native 1 m grid. The largest newly connected component at 4.5 ft had 6,535 cells. At 5 ft, the largest newly connected component had 11,259 cells. The transition is spatially concentrated in the mapped transition GeoJSON and represents one or more low-saddle and pathway crossings in the current terrain/mask model.

This is a terrain-derived static threshold transition. It does not identify the direction, timing, volume or forcing contribution of the water.

## Ocean and river convergence

Ocean and river connected-land results converge at 2 ft and higher in the current raster. That convergence means the traversable land component reached from either seed family has become the same under the model's static rules. It does not prove that an ocean event and a river event would produce the same inundation, or that both sources independently drive the area. Source attribution requires time-dependent boundary forcing, hydraulics and infrastructure data.

## Boundary and mask limitations

The model runs across the terrain collar before results are summarized for the pilot. The collar is still much smaller than the analytical computational domain. The ocean and river masks are research masks built from available coastline, hydrography and candidate water data, not a complete authoritative two-bank river and offshore waterbody product. NoData is not treated as dry land.

The current results are M5 actual-data static analysis and M6-tested research functionality. They are not a forecast, closure determination or independently validated flood map.
