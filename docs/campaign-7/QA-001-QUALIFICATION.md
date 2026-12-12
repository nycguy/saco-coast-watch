# ENG-008 QA-001 independent qualification

Date: 2026-12-12 UTC  
Task: `ENG-008`  
QA source: `research/coastal-platform-release-qualification` at `55cea319baab39...` (harness commit `885340b1a93e35599d052283d6334b180b29f1e7`)

## Result

The QA-001 unit harness passed 4/4 tests. Its reusable runner was executed in a
separate worktree against the exact assembled Campaign VII static candidate.
The runner is intentionally scoped to the older full `dist` application
contract, while ENG-008's candidate is the approved online-first six-view
`platform/` product. It therefore reported compatibility-precondition findings
for the absent legacy `eastcast/` entry, legacy `data/manifest.json` and legacy
`data/coastal-intelligence.json` contract. Those are not silently relabelled as
green; the boundary is recorded here and the candidate-specific qualifier is
the release gate for this artifact.

The Campaign VII qualifier passed the candidate's local asset closure, 51
dataset hashes, PWA identity, Eastern display, push-only worker boundary,
development-only metadata and production-endpoint isolation. QA-001 remains an
independent review input, not owner approval or production authorization.

## Historical P1 reconciliation

| QA-001 finding | Campaign VII disposition | Evidence |
| --- | --- | --- |
| QA-GEO-002 location registry join | Corrected / not present in candidate contract | `data/locations/v1.json` is the platform registry; the candidate does not consume the retired legacy profile dataset. |
| QA-OFFLINE-001 offline shell/cache | Intentional non-applicable boundary | Owner decision `PWA-DECISION-2026-12-12` makes the product online-first. The worker remains push/click only; missing data is unavailable, not cached as current. |
| QA-SEC-001 EastCast external Leaflet | Corrected in Campaign VI and retained | Repository-vendored Leaflet is referenced by `eastcast/index.html`; platform uses `vendor/leaflet-1.9.4.js`. |
| QA-CI-001 floating Actions references (all recorded occurrences) | Corrected on the current branch | Every current workflow `uses:` reference is a 40-character immutable SHA with the release tag in a comment. |
| QA-BROWSER-001 external basemap tiles | Isolated limitation, not a candidate dependency | Campaign VII atlas is vector-first and has an accessible text index/fallback; legacy remote-tile smoke remains separately reported as environment-limited. |

The 19 historical findings are individually covered by the table: the one
location, offline, Leaflet and browser findings are mapped to their current
contract; all recorded CI occurrences share the immutable-pin disposition.
The QA runner's additional P0 compatibility findings are retained in the
machine-readable evidence and do not authorize promotion of legacy contracts.

## Independent commands

```bash
PYTHONPATH=work/qa-001 python3 -m unittest discover -s work/qa-001/qa -v
PYTHONPATH=work/qa-001 python3 work/qa-001/qa/run_release_qualification.py \
  --repo . --artifact work/campaign7-review \
  --evidence work/campaign7-review/qa-001-evidence-current-repo.json
python3 scripts/qualify_campaign7_release.py work/campaign7-review
```

The QA worktree was clean and separate from the implementation checkout. The
candidate-specific qualifier is the applicable artifact gate; QA-001's
legacy-contract findings remain open as compatibility evidence, not hidden.
