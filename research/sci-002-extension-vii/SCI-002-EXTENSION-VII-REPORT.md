# SCI-002 Extension VII: Quantitative coastal intelligence and independent evidence closure

## Outcome

Extension VII produced four compact, tested research products without changing
the production application, deployment order, notification rules, or scientific
reference frames. The recovered Extension V/VI evidence was reconciled rather
than reacquired. The most useful new results are:

* The fixed-window historical atlas independently recomputes Portland peaks,
  same-timestamp astronomical departures, threshold occupancy, quality coverage,
  and native Camp Ellis peaks for January 2018, March 2018, December 2022, and
  January 2024. The prior qualified inventory of 98 Portland threshold episodes
  and 54 72-hour clusters is retained as a reconciled archive result.
* January 10, 2024 reached 13.834 ft MLLW at Portland with a 3.950 ft
  observed-minus-predicted departure. January 13 reached 14.572 ft MLLW with a
  3.370 ft departure. Camp Ellis peaks remain separate native NAVD88 values of
  8.53 ft and 9.43 ft, respectively.
* The 76-segment AOI road network contains 238 noded pieces, 224 snapped graph
  nodes, 2 base components, and 39 degree-three-or-greater intersection
  candidates. Hypothetical removal of terrain-positive segments changes graph
  topology, but this is explicitly a stress test and not a closure, passability,
  travel-time, or flood prediction.
* The exact-AOI building summary covers 361 footprints and 52,084.82 m². The
  envelope query would have overcounted 85 of 446 returned records (19.058%).
  Vulnerability scores are reported as source attributes only. The original
  footprint geometries were not republished, so building-to-scenario polygon
  unions remain gated.
* The recovered NDBC 44007 January 2024 file contains 96 wave records in the
  January 10-11 window and 95 in the January 13-14 window. Maximum significant
  wave heights were 6.9816 m at 11:10Z on January 10 and 6.6403 m at 17:40Z
  on January 13. These are offshore observations and are not local runup or
  flood causality evidence.
* Forecast qualification remains blocked: 2 forecast runs, 139 Portland
  observations, 278 candidate pairs, and 0 eligible pairs. Every candidate was
  rejected for geographic identity mismatch.
* The MGS point archive passes structural integrity checks for 417,175 records,
  with zero missing time, elevation, geometry, duplicate ObjectIDs, or geometry/
  attribute mismatches. Same-cell change screening remains descriptive: 22 event
  pairs, 1,318 candidate cell comparisons, median delta -0.01795 m, and p05/p95
  of -0.25633/+0.16895 m. Source accuracy and controlled repeat-survey error
  budgets remain unknown.

## Products

| Product | Purpose | Maturity | Production status |
|---|---|---|---|
| `results/historical-event-atlas.json` | Reproducible station-scoped historical storm windows | Qualified descriptive evidence | Not production eligible |
| `results/monitoring-history-qualification.json` | NDBC wave statistics and forecast-pair gate | Qualified evidence contract | Not production eligible |
| `results/aoi-network-and-building-sensitivity.json` | AOI topology, scenario sensitivity, building attribute sensitivity | Research-only derivative | Not production eligible |
| `results/terrain-uncertainty-and-validation.json` | MGS structural QC, change-screen uncertainty, raster and model gates | Qualified limitation record | Not production eligible |
| `results/source-manifest.json` | Bytes, hashes, coverage, datums, rights and restrictions | Handoff manifest | Not production eligible |

## Scientific decisions

Portland thresholds remain 12, 13, and 14 ft MLLW. Observed values are paired
only with same-timestamp NOAA astronomical predictions. Camp Ellis values remain
native USGS NAVD88 gage heights and are never converted to Portland MLLW. NDBC
values are offshore observations. No result supports a flood extent, road
closure, damage, safety, forecast-skill, or dynamic-model claim.

The road graph uses EPSG:26919 clipped geometry, source vertices and pairwise
line intersections, with 0.5 m node snapping for topology sensitivity. Building
counts and areas use the previously qualified exact-AOI result. The 446-record
envelope versus 361-record exact-AOI comparison is retained as the boundary
sensitivity test; missing source building geometries prevent a defensible new
scenario polygon union in this branch.

## Gate disposition

Closed or strengthened:

* durable archive recovery and reproducible historical event reconstruction;
* Portland station-scoped descriptive event evidence;
* MGS point archive structural quality control;
* source-frame and method qualification for monitoring evidence;
* negative qualification of the MGS rendered raster as a numeric terrain input;
* AOI network topology and static sensitivity contract.

Still open:

* continuous model-ready bathymetry;
* Camp Ellis sensor-zero continuity and local vertical control;
* independent spatial high-water-mark or closure validation;
* forecast skill and matched operational cohorts;
* source-specific redistribution and derivative-use permissions;
* building polygon scenario unions from authorized original geometry;
* wave/runup validation and dynamic flood modeling.

No external correspondence was sent. No production branch, application asset,
deployment workflow, recurring service, threshold, or notification behavior was
changed.
