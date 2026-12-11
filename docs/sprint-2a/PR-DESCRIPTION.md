# Sprint 2A release candidate: coastal profiles and marine intelligence

## Review boundary

`implementation/sacocast-s2a-location-marine` is based on Sprint 1 candidate
`0bafd38a08dff59198737017512121bbf54a0051`. Review and release Sprint 1
independently; do not merge this branch into the Sprint 1 branch as part of
this work.

## Requirements addressed

The candidate implements the versioned public location registry, default and
persistent selection, applicability/source attribution, Camp Ellis safeguards,
verified ANZ154 official marine forecast parsing, original-text fallback,
native forecast intervals, issuance/freshness handling, optional-source
failure isolation, artifact inclusion, unit/contract tests and responsive
browser coverage at 320/375/390/430/768/1440 px.

## Changed surface

- `data/locations/v1.json`
- `js/location-profiles.js`, `js/marine-forecast.js`, `js/config.js`, `js/app.js`
- `index.html`, `css/app.css`
- artifact build/verification and local validation entry point
- location/marine unit and browser smoke tests
- Sprint 2A schema, source evidence and checkpoint documents

## Release gates

The final gate is the complete pinned `bash scripts/validate-local.sh` run,
including Python/Node/worker/syntax/artifact, existing browser suites and the
new location/marine smoke. No production deployment, main merge, scheduler
change or notification dispatch is part of this candidate.

Latest result: 194 Python tests passed; 255 Node/worker/alert tests passed;
artifact, syntax and all browser suites passed. The S2A screenshots are
`evidence/sprint2a/location-marine-390.png` and
`evidence/sprint2a/location-marine-1440.png`.
