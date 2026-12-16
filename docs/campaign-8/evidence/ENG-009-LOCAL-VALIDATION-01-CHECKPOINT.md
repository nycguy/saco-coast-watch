# ENG-009-LOCAL-VALIDATION-01 checkpoint

Status: implementation tested through the prescribed local validator; independent review and owner/release gates remain open.

## Scope and baseline

- Assignment: `ENG-009-LOCAL-VALIDATION-01` / Package 1 from the immutable queue at `ffb949e7cb517670894d8d9727ccf81ad84c9fae`.
- Independent scope review: `45c5f53928a4f03940dda1d80bc3db69ea6a8687`; Package 1 approved as a disjoint harness change.
- Exact starting commit: `e16a70d0e5105b2f201def1968a56690d1b3722c`.
- Implementation commit: `043b0d14cfc0896d44800ed576e617a4c0ad78a6`.
- Target branch: `implementation/coastal-platform-campaign-8`.
- No production endpoint, workflow, dependency declaration, platform source, service worker, notification, deployment, or Package 2 change was made.

## Change

`scripts/validate-local.sh` now validates an unused loopback port, binds the owned HTTP server explicitly to `127.0.0.1`, verifies the assembled SacoCast marker before running browser consumers, cleans up only its captured PID, and exports one validated origin to the listed map, tide, dashboard, and EastCast consumers. `tests/tide_outlook_smoke.py` accepts that runner origin while retaining its standalone `8765` default. `tests/test_validate_local_contract.py` covers default/alternate ports, occupied ports, wrong-server responses, unavailable artifacts, and origin propagation.

## Evidence

Runtime metadata did not expose the requested model/product/tier/effort settings; no effective values are inferred. The repository-pinned browser runtime was used after installing only `playwright==1.60.0` and `pillow==11.3.0` in workspace-owned paths: Playwright `1.60.0`, Chromium `148.0.7778.96` (revision `1223`), headless.

Passed:

- `bash -n scripts/validate-local.sh`.
- Focused contract/browser-runtime tests: 10 passed.
- Clean default `bash scripts/validate-local.sh` through deterministic stage: 410 Python tests, 283 Node/Worker tests, syntax checks, artifact assembly/verification, and map-fallback smoke passed.
- Clean alternate `SACOCAST_LOCAL_PORT=19767 bash scripts/validate-local.sh` reached the same passing stages.
- Real assembled tide/OFS smoke on non-default `127.0.0.1:19765`: passed.
- Responsive/accessibility smoke on non-default `127.0.0.1:19766`: passed at 320/375/390/430/768/1440 CSS px.
- Negative controls: occupied-port refusal preserved the existing server; wrong-server and unavailable-artifact responses failed closed and the owned server was cleaned up.

Stopped or not passed:

- Both prescribed validator runs stopped at `tests/map_smoke.py`, the unchanged external-map stage: 18 tiles requested, 0 loaded, `blankFraction=0.9871`, with `Insufficient fetched map tiles`. No later validator stages are claimed.
- A separately run Camp Ellis smoke exposed an existing assertion/text mismatch (`does not publish separate tide` expected while the current UI says `does not separate tide...`). It was not changed because it is outside Package 1.
- No Safari, physical-device, owner-preview, deployment, production, notification, or release claim was made.

## Handoff

The implementation is at `043b0d14cfc0896d44800ed576e617a4c0ad78a6` locally. The queue requires independent review before any continuation. A push is permitted only after final branch/writer/PR preflight confirms the named branch is still exactly fast-forwardable and write authorization is present.
