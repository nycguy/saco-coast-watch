# ENG-009-LEDGER-STATE-01 checkpoint

Status: bounded nonproduction evidence-only R2 correction. Production, deployment, live smoke, notification, scientific, and release state were not changed.

## Scope and preflight

- Assignment: ENG-009-LEDGER-STATE-01-ASSIGNMENT.md at 5f55b8eaa7f7ef21766e76e846e4e0f2cc730721.
- Independent scope review: ENG-009-LEDGER-STATE-01-SCOPE-REVIEW.md at 4b20172a4c2f1dd0ed9d486450853e833cdc42e3.
- Independent result review / REWORK: ENG-009-LEDGER-STATE-01-RESULT-REVIEW.md at 95951f6f087095accbb0b21a72a901423748f813.
- Independent result review R2 / REWORK: ENG-009-LEDGER-STATE-01-RESULT-REVIEW-R2.md at 1408d7a50bde614766da6ed0e5f96dda55710146.
- R2 exact head and pre-edit remote head: 68168be319c27fd6f767a640e685a847283b74a1.
- R2 correction changed only tests/campaign8_ledger_state_smoke.py and this evidence path; platform/app.mjs was not changed.
- Rework-required exact head and pre-edit remote head: d392e3f96ed883b0a2a634b6ac2d96fba42a1cce.
- Rework code commits: b699108cfb7989e4ce338ffa074d1cbfdf9c7768 (implementation) and 68a85ed08e94017af94b5d85b7f332e8a214dcc1 (test controls).
- Named branch: implementation/coastal-platform-campaign-8.
- Pre-edit git status: clean; git ls-remote origin refs/heads/implementation/coastal-platform-campaign-8 returned d392e3f96ed883b0a2a634b6ac2d96fba42a1cce; `git diff --name-only d392e3f…HEAD` was empty.
- Pre-edit open-PR query for head:implementation/coastal-platform-campaign-8: no results.
- Post-validation, pre-publication remote head: 68168be319c27fd6f767a640e685a847283b74a1; the same open-PR query returned no results.
- R2 publication: ordinary fast-forward evidence-only push from 68168be319c27fd6f767a640e685a847283b74a1; no force, PR, merge, main, deployment, or other branch write.

Only the registered paths were changed:

- platform/app.mjs
- tests/campaign8_ledger_state_smoke.py
- docs/campaign-8/evidence/ENG-009-LEDGER-STATE-01-CHECKPOINT.md

## Implementation boundary

The Ledger consumer now:

- Captures the original bytes for the two existing catalog/statistics fetches with Response.arrayBuffer(); it does not refetch, reserialize, change global cache policy, or reuse a receipt from cache/LKG.
- Requires both current responses to match the exact data/historical-catalog.json and data/historical-statistics.json rows in the same current publication manifest by byte length and SHA-256.
- Requires v2 product/catalog/statistics identities, matching NOAA station/datum/source identity, typed positive observation coverage, coherent coverage periods/counts, and explicit `episodes` and `clusters` arrays whose counts agree with the shared coverage.
- Creates the verified-empty receipt during publication verification, binding both exact parsed catalog/statistics object references; render checks those references against current state, failed-pair state, and LKG keys before showing No historical events in this catalog. and retained count 0.
- Preserves normal populated event selection. A restored populated LKG can render normally, but a Ledger verification receipt is never restored from it.
- Preserves non-Ledger byte-cap and digest semantics using decoded response text; Ledger alone verifies original fetched bytes.
- Fails closed for missing/malformed manifest, missing or wrong hashes, Web Crypto absence, HTTP failures, v1 identity, malformed input, contradictory/missing cluster rows, incoherent counts, and digest/byte mismatch.

## Offline candidate and browser

The actual user-facing entry point was the assembled offline candidate:

- Candidate: sacocast-campaign8-68a85ed08e94.
- Source: 68a85ed08e94017af94b5d85b7f332e8a214dcc1.
- Assembly: 99 datasets; scripts/qualify_campaign8_release.py returned status=qualified.
- Entry point: http://127.0.0.1:8770/?view=ledger.
- Candidate app.mjs SHA-256: d8bfd9fc40c03bb1d4b5b7c4188bdb334a5d3799165e9deea9010189f1a68dec.
- Candidate data/publication-manifest.json SHA-256: d78038e6e59d821647cc0e3649775d977e34c6fa35053dbf8f90da2055a47b92.
- Positive fixture: unchanged bytes emitted by scripts/build_full_historical_intelligence.py::build from four qualified paired below-threshold Portland samples; catalog 1,822 bytes / SHA-256 d505f93801daabc0dc0f89dd20e72cf151ca499090d9fe4f716f710a0784ffb5; statistics 2,756 bytes / SHA-256 6b606e334af6e087a145a1645ecb5d9df5fddb499ffd0def753e3dedd392ef64.
- v1 negative fixture: unchanged missing-source fallback emitted by scripts/build_platform_artifact.py::build; catalog 121 bytes / SHA-256 359fe9d9b3d5b26f0b29128f4e5f9ff316995546ed4925d71f81c780ba5414bd; statistics 110 bytes / SHA-256 223b7e80538121886e6f6c453db476224f8186f0e21df68d7229b680db297b31.
- Playwright: 1.60.0.
- Chromium revision: 1223, Chrome for Testing 148.0.7778.96.
- Chromium executable SHA-256: adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f.
- SACOCAST_LIVE_SMOKE was not used. No paid tool, live endpoint, private Actions run, external smoke, notification, or production system was touched.

## Commands and results

~~~text
git ls-remote origin refs/heads/implementation/coastal-platform-campaign-8
d392e3f96ed883b0a2a634b6ac2d96fba42a1cce  refs/heads/implementation/coastal-platform-campaign-8

python3 scripts/build_campaign8_candidate.py --offline \
  --output /workspace/eng009-ledger-candidate-rework \
  --commit 68a85ed08e94017af94b5d85b7f332e8a214dcc1 \
  --branch implementation/coastal-platform-campaign-8
candidate_id=sacocast-campaign8-68a85ed08e94 datasets=99 offline=true

python3 scripts/qualify_campaign8_release.py /workspace/eng009-ledger-candidate-rework
status=qualified; datasets=99; locations=8; failures=[]; source_commit=68a85ed08e94017af94b5d85b7f332e8a214dcc1

node --check /workspace/eng009-ledger-candidate-rework/app.mjs
PASS

/workspace/eng009-venv/bin/pip install netCDF4
Successfully installed netCDF4-1.7.5.1.post1 cftime-1.6.6.1 certifi-2026.11.20 packaging-26.4 numpy-2.5.5 (local test dependency only; no repository change)

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_ledger_state_smoke.py \
  --base-url http://127.0.0.1:8770/ \
  --candidate-dir /workspace/eng009-ledger-candidate-rework \
  --metrics-output /workspace/eng009-ledger-metrics-rework.json
BROWSER_LAUNCHED playwrightVersion=1.60.0 browserVersion=148.0.7778.96
PASS: Ledger original-byte manifest binding, producer-emitted empty/fallback fixtures, parsed-reference receipt, populated/LKG behavior, negative controls, navigation, A11Y and readiness
metrics scenarios: normal-populated-navigation-a11y-readiness; verified-producer-shaped-empty-v2; hashed-v1-unavailable; digest-mismatch; missing-hash; http-503; same-length-wrong-digest; missing-exact-manifest-row; hash-matched-contradictory-clusters; hash-matched-missing-clusters; malformed-input; missing-manifest; no-web-crypto-ledger-isolated; cached-empty-followed-by-503-no-zero-receipt; last-known-good-populated-no-receipt-reuse

producer fixture metrics: full builder catalog=1822/d505f93801daabc0dc0f89dd20e72cf151ca499090d9fe4f716f710a0784ffb5; statistics=2756/6b606e334af6e087a145a1645ecb5d9df5fddb499ffd0def753e3dedd392ef64; missing-source fallback catalog=121/359fe9d9b3d5b26f0b29128f4e5f9ff316995546ed4925d71f81c780ba5414bd; statistics=110/223b7e80538121886e6f6c453db476224f8186f0e21df68d7229b680db297b31

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_a11y_tables.py \
  --base-url http://127.0.0.1:8770/
PASS: overflow focus/arrow behavior, bidirectional Tab traversal, fit-table tab exclusion, resize/rerender, and failing catalog control

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_navigation_smoke.py \
  --base-url http://127.0.0.1:8770/
PASS: Campaign VIII canonical navigation, bookmarks, history, context, keyboard and focus at 390/1440

PLAYWRIGHT_BROWSERS_PATH=/workspace/eng009-browsers \
  /workspace/eng009-venv/bin/python tests/campaign8_final_readiness_smoke.py \
  --base-url http://127.0.0.1:8770/
PASS: final readiness science interaction and responsive widths 320/375/390/430/768/1440
~~~

## Control matrix

The dedicated smoke exercised the actual assembled entry point and recorded all scenarios as passing:

| Scenario | Expected result |
| --- | --- |
| Normal populated v2 catalog/statistics | Existing rows, selection, table, navigation, A11Y and readiness preserved |
| Full-producer emitted v2 empty | Exactly zero event rows/focus targets; exact emitted bytes and matching manifest hashes; explicit “No historical events in this catalog.”; retained count 0 |
| Actual missing-source builder v1 fallback | Unavailable; unchanged v1 fallback never treated as verified empty |
| Digest mismatch | Unavailable; no rows or empty receipt |
| Missing manifest hash | Unavailable; no rows or empty receipt |
| Catalog HTTP 503 | Unavailable; no rows or empty receipt |
| Same-length wrong digest with insignificant JSON whitespace | Unavailable; byte length alone never passes while parsed product identity remains unchanged |
| Missing exact statistics manifest row | Unavailable; both Ledger rows are required in the same manifest |
| Hash-matched contradictory clusters | Unavailable; explicit cluster count/array coherence required |
| Hash-matched missing clusters | Unavailable; producer-shaped v2 cluster array required |
| Malformed episodes input | Unavailable; no crash, rows, or empty receipt |
| Missing manifest | Unavailable; no rows or empty receipt |
| No Web Crypto isolated Ledger probe | Ledger unavailable; unrelated Island View Street verifier was withheld from boot by a scoped 503 route |
| Cached empty followed by catalog HTTP 503 | Unavailable; cached empty does not manufacture zero or reuse a receipt |
| Catalog HTTP 503 with populated LKG | Populated LKG selection/table retained; no receipt reuse and no manufactured zero |

## Limits and handoff

This is a nonproduction checkpoint only. Physical Safari/iPhone/VoiceOver, hosted HTTPS, live external smoke, production deployment, owner release authorization, and the unchanged legacy remote-map gate were not claimed. The full repository validator was not rerun because this scoped checkpoint used the exact assembled candidate and its targeted pinned browser controls; the inherited A11Y, navigation, and final-readiness suites passed as listed above.

Review handoff: independently inspect the evidence-only R2 test/evidence commit against result review R2 1408d7a50bde614766da6ed0e5f96dda55710146. Product code remains at 68a85ed08e94017af94b5d85b7f332e8a214dcc1; no new product defect was established. Do not accept this result as its executor or open a successor from this task.

