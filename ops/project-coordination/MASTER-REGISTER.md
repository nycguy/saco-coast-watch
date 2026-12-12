# Project coordination master register

Updated for ENG-006 Campaign V on 2026-12-12 UTC. This register records the durable integration checkpoint on `implementation/coastal-platform-campaign-5`; it does not authorize a merge, production deployment, notification activation or production-infrastructure change.

| Task | Branch / checkpoint | Status | Verified result | Evidence |
| --- | --- | --- | --- | --- |
| ENG-005 historical intelligence | `implementation/coastal-platform-campaign-4` @ `40dde58` | Integrated | Full catalog, event explorer, comparisons, descriptive statistics, provenance and export contracts retained | `data/historical-*`; `docs/campaign-5/ACCEPTANCE-REPORT.md` |
| UX-004 hybrid interface | `implementation/coastal-platform-hybrid-ux` @ `fb47578` | Integrated | Signal Board, Coastal Outlook, Coastal Atlas, Evidence Ledger, Science and Monitor shell integrated as the isolated Campaign V product | `platform/index.html`; `platform/app.mjs`; browser screenshots |
| LIVE-001 operational sources | `research/coastal-operational-sources` @ `1b0647a` | Integrated | NERACOOS ERDDAP catalog (285 datasets) and the two qualified UNE Spotter observations are published with native identity, timestamps, fields and missingness | `data/research/live-001`; `docs/parallel-campaigns/evidence/neracoos-qualification-2026-12-12.json` |
| GIS-005 geographic intelligence | `research/coastal-gis-integration` @ `b86a0fd` | Integrated with gate | Compact terrain, road profiles, 3DHP flowline and NOAA ENC context are visible in the Atlas inventory with CRS/datum and research-only limits | `data/research/gis-005`; `research/gis-005/ARCHIVE-HANDOFF-ADDENDUM.md` |
| IMPACT-001 impact evidence | `research/coastal-impact-evidence` @ `3749afe` | Integrated | Permission-cleared 16-record evidence library and event dossiers remain source-linked, uncertain and validation-only | `data/research/impact-001`; `research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json` |
| INFRA-004 archive handoff | `research/shared-data-infrastructure` @ `c144db3` | Verified handoff; AOI gate remains blocked | 21-chunk archive is checksum-verified in the handoff; exact GIS source-materialization AOI reproducibility cannot be claimed until the exact AOI/source pair is available | `docs/research/shared-data-infrastructure/25-INFRA-004-VERIFICATION.json`; `research/gis-005/ARCHIVE-HANDOFF-ADDENDUM.md` |
| FCST forecast verification | `research/coastal-forecast-verification` @ `478c914` | Integrated as no-claim evidence | 0 eligible forecast/observation pairs; no accuracy, threshold, timing or skill statistic is displayed | `docs/forecast-verification/FCST-001-PAIR-INVENTORY.json` |
| QA-001 independent qualification | `research/coastal-platform-release-qualification` @ `d6e8fc5` | Consumed assignment; harness not available in this checkout | QA independence and release-boundary requirements are preserved; no QA-001 final release claim is made | `docs/parallel-campaigns/QA-001-ASSIGNMENT.md` |
| ENG-006 Campaign V | `implementation/coastal-platform-campaign-5` | **Development candidate verified** | 50-dataset immutable artifact, browser/mobile smoke, 345 Python tests, 261 Node tests, schema/artifact validation and independent Campaign III compatibility review passed | `docs/campaign-5/ACCEPTANCE-REPORT.md`; `docs/campaign-5/evidence/` |

## Restrictions

- SacoCast remains the existing root product; the Campaign V application is isolated under `platform/` and `artifacts/coastal-intelligence-platform/` with its own product and storage namespaces.
- No main merge, production deployment, production notification activation, recurring schedule, Worker/D1 write, or production infrastructure mutation was performed.
- The preview is a nonproduction local artifact exposed through the Cloud preview portal only.
