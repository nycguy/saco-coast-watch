# ENG-009 handoff: SCI-002 Extension VII

## Consumer contract

ENG-009 may use the compact JSON products for isolated research review, schema
adapter tests, provenance display experiments, and non-production analysis. The
products are not deployment inputs and must not alter live thresholds, alerts,
road status, flood claims, or forecast wording.

### Historical station evidence

Read `results/historical-event-atlas.json` for Portland station-scoped MLLW
evidence and native Camp Ellis NAVD88 peaks. The Portland threshold contract is
fixed at 12/13/14 ft MLLW. Treat `coverage_fraction`, `missing_or_nonqualified_rows`,
and `gaps_over_12min_count` as first-class fields. A null same-timestamp
prediction means departure is unavailable, not zero.

### Monitoring evidence

Read `results/monitoring-history-qualification.json` for offshore NDBC wave
context and the forecast-pair gate. NDBC is not a local shoreline sensor. The
forecast product identity, geographic identity, vertical datum, and pair status
must remain visible. Forecast skill is not qualified because the candidate pair
count is 278 and eligible pair count is zero.

### AOI roadway and building evidence

Read `results/aoi-network-and-building-sensitivity.json` for static road network
topology and hypothetical terrain-positive segment stress tests. Do not label
removed segments as closed or impassable. The building summary is an exact-AOI
attribute/area summary only. Do not infer flood depth, damage, occupancy, or
critical-facility absence from it. Spatial building scenario intersections remain
gated until the authorized original footprint geometry is recovered.

### Terrain uncertainty

Read `results/terrain-uncertainty-and-validation.json` for MGS structural QC,
same-cell change-screen statistics, numeric-raster qualification, and dynamic
model blockers. Preserve null accuracy and minimum-detectable-change fields.
Do not convert descriptive same-cell deltas into a terrain error budget.

## Provenance and restrictions

`results/source-manifest.json` binds the recovered archives to byte counts,
SHA-256 values, coverage, native reference frames, and rights boundaries. Raw
NOAA, USGS, NDBC, NWS, MGS, and restricted ArcGIS response files remain private
or source-restricted. Only compact derived evidence is published in this branch.

No external correspondence was sent. No production or deployment files were
changed. Any future promotion requires the existing development and deployment
order plus independent scientific review of the open gates.
