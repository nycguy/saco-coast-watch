# ENG-009 handoff: SCI-002 Extension VIII

## Available now

Use `results/archive-wide-event-atlas.json` for compact archive-wide historical evidence and `results/archive-wide-event-catalog.csv` for tabular episode review. The figure in `figures/archive-wide-event-atlas.png` is a review aid, not a production asset.

The product is bound to the recovered DATA-003 normalized Portland archive and qualified event catalogue by SHA-256 values. It reports 937,688 observation rows, 942,480 prediction rows, 98 threshold episodes, and 54 descriptive clusters. It preserves the 12/13/14 ft MLLW Portland contract and native Camp Ellis NAVD88 separation.

Additional compact products are available:

- `results/cross-station-wave-qualification.json` contains Camp Ellis coverage, exact timestamp relationships, and NDBC QC sensitivity.
- `results/road-terrain-network-qualification.json` contains endpoint-tolerance, noded-network, boundary-interface, terrain-centerline, and static connectivity sensitivity results.
- `results/building-and-protective-infrastructure.json` contains exact scenario unions and protective-geometry vertical-field qualification.
- `results/scientific-gate-matrix.json` records what Extension VIII strengthened and what remains open or blocked.

## Consumer restrictions

ENG-009 may use these files for research review, schema adapter tests, provenance display experiments, and non-production analysis. Do not use them to change live thresholds, alerts, road status, flood claims, forecast wording, or deployment behavior. Do not interpret annual counts as return periods or trends. Do not compare Camp Ellis native values to Portland MLLW values without a separately qualified vertical relationship.

## Open gates

The Extension VII monitoring, terrain, network, building, and scientific-gate products remain authoritative for their existing scopes. Extension VIII adds quantitative archive-wide evidence but does not close the remaining sensor-zero, bathymetry, spatial-validation, protective-crest, pavement, permission, forecast-identity, or dynamic-model gates.
