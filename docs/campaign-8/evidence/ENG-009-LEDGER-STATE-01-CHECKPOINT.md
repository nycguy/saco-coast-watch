# ENG-009-LEDGER-STATE-01 checkpoint

Status: bounded nonproduction code and evidence checkpoint published. Production, deployment, live smoke, notification, scientific, and release state were not changed.

## Scope and preflight

- Assignment: ENG-009-LEDGER-STATE-01-ASSIGNMENT.md at 5f55b8eaa7f7ef21766e76e846e4e0f2cc730721.
- Independent scope review: ENG-009-LEDGER-STATE-01-SCOPE-REVIEW.md at 4b20172a4c2f1dd0ed9d486450853e833cdc42e3.
- Required baseline and pre-edit remote head: 5b378e8ba7297f90e93677d278b72c0adbf939c8.
- Code checkpoints: 76d8b59e99c30a5701ffede28b77f1762749a7af (implementation) and e55c9df1a443d43dbc5a4144317e2cd8654740f2 (byte-exact correction).
- Named branch: implementation/coastal-platform-campaign-8.
- Pre-edit git status: clean; git ls-remote origin refs/heads/implementation/coastal-platform-campaign-8 returned the required baseline.
- Pre-edit open-PR query for head:implementation/coastal-platform-campaign-8: no results.
- Post-validation, pre-publication remote head: 5b378e8ba7297f90e93677d278b72c0adbf939c8; the same open-PR query returned no results.
- Code publication: ordinary fast-forward pushes from 5b378e8… to 76d8b59… and then to e55c9df…; no force, PR, merge, main, deployment, or other branch write.

Only the registered paths were changed:

- platform/app.mjs
- tests/campaign8_ledger_state_smoke.py
- docs/campaign-8/evidence/ENG-009-LEDGER-STATE-01-CHECKPOINT.md

## Implementation boundary

The Ledger consumer now:

- Captures the original bytes for the two existing catalog/statistics fetches with Response.arrayBuffer(); it does not refetch, reserialize, change global cache policy, or reuse a receipt from cache/LKG.
- Requires both current responses to match the exact data/historical-catalog.json and data/historical-statistics.json rows in the same current publication manifest by byte length and SHA-256.
- Requires v2 product/catalog/statistics identities, matching NOAA station/datum/source identity, typed positive observation coverage, coherent coverage periods/counts, and an episode array whose count agrees with the manifest-derived coverage.
- Renders No historical events in this catalog. and retained count 0 only for the fresh, current-render receipt created from coherent explicit zero episode/cluster counts and positive validated observation coverage.
- Preserves normal populated event selection. A restored populated LKG can render normally, but a Ledger verification receipt is never restored from it.
- Fails closed for missing/malformed manifest, missing or wrong hashes, Web Crypto absence, HTTP failures, v1 identity, malformed input, incoherent counts, and digest/byte mismatch.

## Offline candidate and browser

The actual user-facing entry point was the assembled offline candidate:

- Candidate: sacocast-campaign8-e55c9df1a443.
- Source: e55c9df1a443d43dbc5a4144317e2cd8654740f2.
- Assembly: 99 datasets; scripts/qualify_campaign8_release.py returned status=qualified.
- Entry point: http://127.0.0.1:8768/?view=ledger.
- Candidate app.mjs SHA-256: c2e0c4132f13f77327cc561643f4c1bfc2c1a1bf07415f8f4b88daaf541a9f49.
- Candidate data/publication-manifest.json SHA-256: b847c12d9be3db69d4a41c96665066687f9b7fd8dc7754430139a1a013dc9a0f.
- Playwright: 1.60.0.
- Chromium revision: 1223, Chrome for Testing 148.0.7778.96.
- Chromium executable SHA-256: adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f.
- SACOCAST_LIVE_SMOKE was not used. No paid tool, live endpoint, private Actions run, external smoke, notification, or production system was touched.

## Commands and results

~~~text
git ls-remote origin refs/heads/implementation/coastal-platform-campaign-8
5b378e8ba7297f90e93677d278b72c0adbf939c8  refs/heads/implementation/coastal-platform-campaign-8

python3 scripts/build_campaign8_candidate.py --offline \
  --output /workspace/eng009-ledger-candidate \
  --commit e55c9df1a443d43dbc5a4144317e2cd8654740f2 \
  --branch implementation/coastal-platform-campaign-8
candidate_id=sacocast-campaign8-e55c9df1a443 datasets=99 offline=true

python3 scripts/qualify_campaign8_release.py /workspace/eng009-ledger-candidate
status=qualified; datasets=99; locations=8; failures=[]

node --check /workspace/eng009-ledger-candidate/app.mjs
PASS

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_ledger_state_smoke.py \
  --base-url http://127.0.0.1:8768/ \
  --candidate-dir /workspace/eng009-ledger-candidate \
  --metrics-output /workspace/eng009-ledger-metrics.json
BROWSER_LAUNCHED playwrightVersion=1.60.0 browserVersion=148.0.7778.96
PASS: Ledger original-byte manifest binding, verified-empty receipt, populated/LKG behavior, negative controls, navigation, A11Y and readiness

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_a11y_tables.py \
  --base-url http://127.0.0.1:8768/
PASS: overflow focus/arrow behavior, bidirectional Tab traversal, fit-table tab exclusion, resize/rerender, and failing catalog control

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_navigation_smoke.py \
  --base-url http://127.0.0.1:8768/
PASS: Campaign VIII canonical navigation, bookmarks, history, context, keyboard and focus at 390/1440

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_final_readiness_smoke.py \
  --base-url http://127.0.0.1:8768/
PASS: final readiness science interaction and responsive widths 320/375/390/430/768/1440
~~~

## Control matrix

The dedicated smoke exercised the actual assembled entry point and recorded all scenarios as passing:

| Scenario | Expected result |
| --- | --- |
| Normal populated v2 catalog/statistics | Existing rows, selection, table, navigation, A11Y and readiness preserved |
| Producer-shaped offline v2 empty | Exactly zero event rows/focus targets; explicit “No historical events in this catalog.”; retained count 0 |
| Hashed v1 responses | Unavailable; never treated as verified empty |
| Digest mismatch | Unavailable; no rows or empty receipt |
| Missing manifest hash | Unavailable; no rows or empty receipt |
| Catalog HTTP 503 | Unavailable; no rows or empty receipt |
| Malformed episodes input | Unavailable; no crash, rows, or empty receipt |
| Missing manifest | Unavailable; no rows or empty receipt |
| Catalog HTTP 503 with populated LKG | Populated LKG selection/table retained; no receipt reuse and no manufactured zero |

## Limits and handoff

This is a nonproduction checkpoint only. Physical Safari/iPhone/VoiceOver, hosted HTTPS, live external smoke, production deployment, owner release authorization, and the unchanged legacy remote-map gate were not claimed. The full repository validator was not rerun because this scoped checkpoint used the exact assembled candidate and its targeted pinned browser controls; the inherited A11Y, navigation, and final-readiness suites passed as listed above.

Review handoff: independently inspect code commit e55c9df1a443d43dbc5a4144317e2cd8654740f2 and the superseding evidence commit, then decide whether the bounded nonproduction fix is accepted. Do not accept this result as its executor or open a successor from this task.

