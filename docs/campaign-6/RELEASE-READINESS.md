# ENG-007 release readiness matrix

Status: **isolated development checkpoint; not release ready**
Checkpoint: `a29b7f69ccd397ee84defcf49ab771e8362df9d6`

| Gate | Evidence | Status |
| --- | --- | --- |
| PWA manifest and stable standalone identity | Manifest/link/icon tests; six-width browser smoke | Pass in emulation |
| SacoCast branding and install education | Manifest, Apple metadata, Monitor instructions | Pass in emulation |
| Permission request is deliberate | No initial request assertion; explicit control path | Pass in emulation |
| Push receipt/click/deep-link contract | Service-worker syntax and scoped payload tests | Pass, nonproduction only |
| Current data after notification click | `freshDataRequired` route contract plus no-store application fetch | Pass by contract; live push not tested |
| Preference, test, disable, delete UX | Local deterministic rehearsal | Pass locally; no backend |
| Backend enrollment/evaluation/queue | NOTIFY-003 remains separately gated | Blocked / not dispatched |
| Independent QA-001 qualification | Current QA register is partial | Open |
| Physical iPhone install/standalone/locked delivery | Requires named owner device | Open |
| Scientific alert classes | Source/model gates remain explicit | Open by class |
| GIS exact AOI reproducibility | GIS-005 source-materialization gate unavailable in checkout | Open |
| Forecast skill | Independent eligible pairs remain zero | Open |
| Production reliability | OPS-001 72-hour cohort not yet accepted | Open |
| Cost and production restrictions | No new service, schedule, deployment, subscriber or secret change | Pass |

Release authorization requires NOTIFY-002/003/004 evidence, owner-controlled physical-device evidence, OPS-001 acceptance, applicable SCI-002 gates and a separate explicit owner authorization. This branch must not be merged or deployed under ENG-007.
