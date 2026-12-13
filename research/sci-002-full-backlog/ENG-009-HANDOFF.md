# ENG-009 Handoff: SCI-002 Full Backlog Checkpoint

## Ready for engineering integration

- `results/s1/s1-results.json` and companion event, cluster, gap-sensitivity
  tables provide a deterministic Portland threshold-event contract.
- `results/s2/s2-reproduction.json` provides archive-wide coverage,
  cross-station relationship, lag-sensitivity, seasonal and holdout metrics.
- `results/s3-terrain-road-audit.json` provides the qualified terrain baseline
  for Eagle Avenue, Island View Avenue and Surf Street.
- `results/s5-s8/s6-monitoring-contract-audit.json` and
  `results/s5-s8/s6-source-contracts.json` define the observation and forecast
  identity checks. Current historical forecast gate is 0 eligible of 278.
- `results/s5-s8/s7-s8-decision-package.json` is the compact gate and owner
  decision queue for the next research cycle.
- `results/privacy-remediation.json` records the sanitized current-tree
  manifest and the package-wide identifier scan. Do not copy the historical
  recovery ledger from prior commits into consumer branches.
- `CONTINUATION-HANDOFF.md` and `results/continuation/manifest.json` provide
  the incremental sanitized handoff. New products include independent NDBC
  benchmark verification, public building geometry recomputation, road and
  terrain alignment, and bathymetry/spatial-validation gate qualification.

## Non-negotiable implementation limits

1. Portland thresholds are 12, 13 and 14 ft MLLW only.
2. Camp Ellis values remain native NAVD88. Do not use them as Portland
   threshold values.
3. Eagle and Island View values are terrain-centerline observations, not
   pavement or closure elevations.
4. Synthetic numerical tests do not authorize a site dynamic model or a
   forecast product.
5. No raw UNE, Drive, signed URL, restricted source, or private identifier is
   included in this handoff.
6. No scheduled collection, paid API, production deployment, or notification
   behavior is authorized by this checkpoint.

7. The continuation building product is source geometry and source
   vulnerability-attribute validation only. Scenario polygons were not
   regenerated from compact counts. The NDBC product does not claim raw QC1,
   QC3, or variable-missingness results.

## Next queue

Consume the continuation products as research-only inputs. Preserve the
P0/P1 decision queue for owner approval, especially the raw NDBC transfer,
continuous bathymetry/common vertical reference, georeferenced historical
validation, pavement-specific survey/point-cloud evidence, and building
scenario geometry rights. Keep the application implementation on the existing
development and deployment order.
