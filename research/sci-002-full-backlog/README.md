# SCI-002 Full Coastal Science and Data Intelligence Campaign

This package is the owner-directed 14-hour S0-S8 research queue. It is research-only and does not modify the production PWA, notification system, deployment order, recurring services, thresholds, or engineering branch.

## S0 recovery ledger

The existing DATA-003 analysis archive was recovered from the private SacoCast Research Data Drive folder using the previously registered object `DATA-003-package-h-analysis.zip.part-000`. The downloaded object was independently hashed before extraction. No completed archive acquisition was repeated from public sources.

The recovered normalized inputs include 937,688 Portland observations, 942,480 predictions, 932,430 Camp Ellis records, NDBC profiles, UNE profiles, and the prior 98-episode/54-cluster catalogue. Raw and source-specific records remain private. Only compact derived research products are published in this branch.

## Queue

- S0: recovery ledger, source hashes, environment and test harness.
- S1: independent Portland event reconstruction and uncertainty.
- S2: multi-source coastal, compound-event and monitoring relationships.
- S3: terrain/LiDAR/road profiles and 3D research products.
- S4: building, infrastructure and static connectivity sensitivity.
- S5: numerical verification without premature site modeling.
- S6: monitoring and forecast data contracts.
- S7: independent audit and decision-ready handoffs.
- S8: reserve work only where genuinely new evidence exists.

## Current verified checkpoint

The first integrated full-backlog checkpoint includes completed S0 through S8,
with S4 completed as an independent spatial audit. The remaining items are
scientific gates that correctly stay open, not unfinished processing that can
be closed by relabeling existing derivatives.

S1 independently reproduces 98 Portland threshold episodes and 54 72-hour
clusters exactly. The nominal 18-minute hit-gap rule is the stable rule used
by the prior catalog; sensitivity spans 102 episodes at six minutes to 95 at
60 minutes. S2 independently reproduces 910,300 strict Portland/Camp Ellis
pairs and finds weak anomaly association after removing the shared tide
signal (Pearson r = 0.111988; Spearman rho = 0.105096). These are descriptive
relationships, not datum transfer or forecast skill.

The recovered native 1 m terrain archive independently yields centerline
terrain minima of 2.680 m (8.793 ft) NAVD88 on Eagle Avenue and 2.900 m
(9.514 ft) NAVD88 on Island View Avenue. The pavement-specific gate remains
open because these are raster-derived terrain samples on E911 centerlines,
not pavement, curb, driveway, or closure surveys.

S5 numerical checks pass only as synthetic benchmarks. S6 monitoring and
forecast contracts pass structurally, but the existing 278 forecast candidate
pairs remain zero eligible because of geographic identity mismatch. S7/S8
preserve the owner decision queue and keep actual-site dynamic modeling,
forecast skill, continuous bathymetry, cross-datum transfer, and operational
publication blocked until their evidence gates are satisfied.

The independent S4 audit reproduces 78 source road features, 76 AOI
intersections, 85 clipped geometry parts and 7,231.825 m of centerline. It
also reproduces one AOI-intersecting protective geometry with 157.505 m² area
and 52.014 m boundary length after EPSG:4326 to EPSG:26919 reprojection.
The accessible MGS exhibit contains 4,906 records, 3,442 marked primary-AOI;
it is not the complete private 417,175-record archive. An Island View Street
public-low-point versus ledger discrepancy of 0.17 m is preserved as
unresolved, and the authorized building response geometry was unavailable for
a fresh polygon-union rerun.

## Privacy remediation

The current checkpoint’s recovery ledger exposed private provider identifiers.
The current tree has been sanitized without rewriting history or changing
sharing permissions. Archive size and SHA-256 evidence remain intact, all
provider identifiers are omitted, and a whole-package regression scan now
covers manifests, reports, scripts and tests. See
`results/privacy-remediation.json`.

## Continuation evidence recovery

The sanitized continuation under `results/continuation/` adds independent
checks without publishing private storage identifiers or raw restricted bytes.
The NDBC benchmark reconciliation validates 95 January storm-window records
and the reported peaks, but raw record-level QC and missingness remain blocked
by the unchanged transfer dependency. Public building geometry was independently
queried and recomputed: 446 source features, 361 exact-AOI intersections,
52,084.818599 m2 union area, and no invalid geometries. The result validates
source geometry and `VA_Score` only; it does not recreate scenario polygons or
infer damage, depth, occupancy, or closure.

The recovered terrain archive was independently aligned to E911 centerlines.
Eagle Avenue remains 2.680 m / 8.792651 ft NAVD88 and Island View Avenue
2.900 m / 9.514436 ft NAVD88. The +/-3 m land-candidate corridor is explicitly
only a screening proxy. Island View Street’s 0.170 m centerline-versus-derived
low-point difference is retained as a derivative discrepancy. No classified
point cloud was present, so the pavement-specific gate remains open.

The new bathymetry/validation audit finds 287 NOAA ENC depth polygons, 1,498
native soundings, 72.043% primary-AOI USGS 3DHP waterbody coverage and 121.657
km of domain-clipped flowlines. Common vertical reference, continuous
model-ready bathymetry, independent spatial validation and dynamic modeling
remain closed. See `CONTINUATION-HANDOFF.md` and its manifest.

## Restrictions

Portland thresholds remain 12/13/14 ft MLLW. Camp Ellis remains native NAVD88. NOAA H08258 remains native Mean Low Water. No unsupported datum transfer, return-period claim, operational closure claim, forecast-skill claim, dynamic site model, raw restricted-data publication, or external correspondence is authorized.
