# SCI-002 Full Backlog Campaign Report

## Scope

This checkpoint executes the owner-directed S0-S8 queue against the recovered
qualified archives. It publishes compact reproducible derivatives only. No
production application, deployment workflow, recurring service, threshold,
notification route, or external correspondence was changed.

## Privacy remediation

The prior current-tree checkpoint contained private provider identifiers in
two package files. The current tree removes them, retains the recovered
archive byte count and SHA-256, and adds a whole-package privacy regression
test. Historical Git commits remain unchanged by policy; identifiers alone do
not establish public access, so owner-controlled storage permission review is
the remaining administrative action.

## Work-package results

| Package | Result | Evidence |
|---|---|---|
| S0 | Complete recovery ledger and source hash verification | `results/s0-source-recovery.json` |
| S1 | Complete, independent event and gap sensitivity reconstruction | `results/s1/` |
| S2 | Complete archive-wide station relationship and NDBC qualification rerun | `results/s2/` |
| S3 | Complete terrain baseline and road alignment QA; pavement gate remains open | `results/s3-terrain-road-audit.json`, `results/s3-road-terrain-qa.png` |
| S4 | Complete independent spatial exposure and infrastructure audit; evidence gates remain open | `results/s34/` |
| S5 | Synthetic numerical and connectivity verification passed; no site model authorized | `results/s5-linear-wave-verification.json`, `results/s5-s8/s5-physics-verification.json` |
| S6 | Monitoring and forecast contract audit passed structurally; 0/278 forecast pairs eligible | `results/s5-s8/s6-monitoring-contract-audit.json` |
| S7 | Scientific gate audit and implementation-ready decision queue published | `results/s5-s8/s7-s8-decision-package.json` |
| S8 | Reserve disposition completed; no blocked repeat acquisition | same decision package |

## Continuation evidence

| Track | New qualified result | Evidence |
|---|---|---|
| NDBC raw-wave verification | January summary benchmark independently reconciled: 95 storm-window records, 1,485 prior qualified January profiles, expected units; record-level QC/missingness remain blocked | `results/continuation/ndbc/` |
| Building geometry | 446 public features queried; 361 exact-AOI intersections; 52,084.818599 m2 union area; 0 invalid geometries; source `VA_Score` distribution preserved | `results/continuation/buildings/geometry-audit.json` |
| Road/LiDAR alignment | Eagle 2.680 m and Island View Avenue 2.900 m NAVD88 confirmed; Island View Street 0.170 m derivative discrepancy; no classified point cloud found | `results/continuation/roads/alignment-audit.json` |
| Bathymetry and validation | 287 ENC depth polygons, 1,498 soundings, 72.043% primary-AOI USGS 3DHP waterbody coverage, 121.657 km flowlines; common datum and spatial validation remain closed | `results/continuation/gates/qualification.json` |

## Quantitative findings

- Portland archive: 937,688 rows, 921,179 qualified, no duplicate timestamps.
- Fresh detector: 98 episodes, 54 clusters, seven episodes at or above 13 ft
  MLLW, one at or above 14 ft MLLW, maximum 14.572 ft MLLW.
- Qualified Portland gaps over six minutes: 521; maximum 194,040 seconds.
  Raw archive cadence remained six minutes throughout.
- Camp Ellis normalized archive: 932,420 unique timestamps, 916,925 approved,
  15,495 provisional; 31 gaps over six minutes, maximum 612 minutes.
- Strict cross-station pairs: 910,300. Daily-mean Pearson correlation is
  0.854350, while the anomaly correlation is only 0.111988. No datum transfer
  is implied.
- Native terrain centerline minima: Eagle Avenue 2.680 m / 8.793 ft NAVD88;
  Island View Avenue 2.900 m / 9.514 ft NAVD88.
- Independent S4 geometry audit: 78 road source features, 76 clipped features,
  85 geometry parts and 7,231.825 m; one protective geometry intersects the
  AOI with 157.505 m² area and 52.014 m boundary length.
- MGS public exhibit: 4,906 records, 3,442 marked primary-AOI. This is not the
  complete private 417,175-record archive. The Island View Street 0.17 m
  discrepancy against the prior ledger remains unresolved.
- Synthetic finite-volume transport refinement ratios: 1.965 and 1.982;
  maximum mass error below 2e-17. The separate periodic wave verification
  also passes its analytic convergence and mass checks.

## Scientific gates

The following remain not passed: current Camp Ellis sensor-zero continuity,
continuous model-ready bathymetry with common vertical control, independent
spatial historical validation, protective crest evidence, MGS and UNE reuse
permissions, authentic same-identity forecast skill, pavement-specific
roadway survey evidence, orthophoto alignment, exact building polygon-union
recomputation, and protective crest elevation. These gates are preserved in the decision package;
they are not inferred closed from archive correlations or synthetic tests.

## Tests

The integrated package passed 23 deterministic `unittest` tests, plus 8
continuation tests, Python
compilation for all package scripts and tests, JSON validation, artifact hash
comparisons for the parallel packages, and privacy assertions against known
private Drive identifiers. Source-specific raw archives remain private.

## Engineering handoff

ENG-009 may consume the compact results as research-only contracts and static
screening inputs. It must not expose raw restricted archives, convert Camp
Ellis NAVD88 to Portland MLLW, present centerline terrain as pavement, or
activate any scheduled forecast or dynamic model path.
