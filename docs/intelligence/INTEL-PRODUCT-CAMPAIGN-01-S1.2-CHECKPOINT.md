# INTEL-PRODUCT-CAMPAIGN-01-S1.2 checkpoint

Status: implementation and deterministic validation complete; awaiting independent review of the evidence-bearing commit
Parent segment: `INTEL-PRODUCT-CAMPAIGN-01-S1`
Engineering branch: `implementation/coastal-intelligence-product-campaign-1`
Production effect: none; no deployment, Worker/D1, schedule, notification, acquisition, or main-branch change was made.

## Scope and implementation

S1.2 adds provenance and replay hardening to the nonproduction Signal Board presentation contract. It adds no acquisition path, durable schema, local-impact logic, or production behavior.

- `f367f0d5237bea21b1f58626b86181c2ac72b24e` — `Add Signal Board provenance disclosure`.
- `05e7b24164fcf48b6b335568744735dc11b23f25` — `Harden Signal Board replay provenance`.
- `158d3d7ddcb03c1ae7c00d77f29d818a0eb9a762` — `Require explicit Signal Board snapshot freshness`.
- The evidence disclosure now shows source quality at the evaluation anchor and a timing contract for the fixed anchor, 24-hour window, 72-hour window, baseline, and comparison-current timestamps.
- `buildSignalBoard({at})` now honors a captured replay anchor when no second argument is supplied; all windows and comparisons use that single anchor.
- Empty model input is explicitly `missing`, and wrapper-only publication timestamps cannot make a stale or unspecified current snapshot appear fresh.
- Provenance timestamps are rendered as machine-readable UTC ISO `<time datetime>` values while retaining the localized ET display.
- Regression coverage includes exact lower/upper forecast-window fenceposts, replay input anchors, empty model state, keyboard-open evidence disclosure, 1440/390/375/320px browser widths, and no horizontal overflow.
- Portland thresholds remain exactly Minor `12.0`, Moderate `13.0`, Major `14.0` ft MLLW. Source roles, Camp Ellis RR9 meaning, and the no-local-impact boundary remain unchanged.

## Verification

- `node tests/signal_board_unit.mjs`: 30 Signal Board cases passed.
- `node --test tests/signal_board_unit.mjs tests/hazard_modes_unit.mjs tests/event_consolidation_unit.mjs tests/publication.test.mjs`: 4 files passed.
- Full `node --test tests/*.mjs alerts/test/*.test.mjs`: 293 tests passed.
- Full `python3 -m unittest discover -s tests -v`: 205 tests passed.
- JavaScript syntax checks and `git diff --check`: passed.
- `python3 scripts/build_validation_artifact.py dist`: assembled the validation artifact.
- `python3 scripts/verify_site_artifact.py dist`: required files, references, schemas, and critical data contracts passed.
- `PLAYWRIGHT_BROWSERS_PATH=/workspace/saco-coast-watch/.playwright-browsers SACOCAST_PYTHON=python3 bash scripts/validate-local.sh`: passed all deterministic suites, including map, tide/briefing, six responsive/accessibility viewports, weather alerts, Camp Ellis, Signal Board, EastCast, and push UI.
- Browser runtime: Playwright 1.62.0, managed Chromium `151.0.7922.34`.

## Browser evidence

The dedicated Signal Board smoke served the assembled `dist` artifact. It verified supported rendering, source roles, Portland boundaries, no horizontal overflow, live-region attributes, machine-readable timestamps, keyboard disclosure opening, malformed/model-error transitions, and provenance layout at 1440px, 390px, 375px, and 320px.

- [Desktop 1440px evidence](evidence/signal-board-1440.png) — SHA-256 `98258767706aa6b3e08f101324825414a87eb92c0a1707cb5ed26809f2b193ea`.
- [Mobile 390px evidence](evidence/signal-board-390.png) — SHA-256 `76401887e0a773db2563331ff1c741840032badd410167b730d89cf72e19bc54`.

The evidence is deterministic fixture evidence, not live-production acceptance.

## Review and limitations

- Independent audit of the prior S1.2 implementation identified replay-anchor, empty-model, wrapper-freshness, timestamp precision, and fencepost/accessibility gaps; all were addressed in `05e7b24` with regression coverage and a clean full validation rerun.
- Final independent review of this evidence-bearing checkpoint commit is still required.
- This remains nonproduction. No live release, physical iPhone/PWA acceptance, Cloudflare, Worker/D1, notification, schedule, or new data acquisition was performed.
- The board remains a presentation contract over existing current/publication state; it does not implement Atlas/Ledger or local property, road, closure, routing, splashover, or overwash claims.

## Next action

Obtain independent fresh-context review of the evidence-bearing checkpoint commit. If it passes, hand the published branch, exact commits, evidence hashes, and limitations to the coordinator/owner. No production action is authorized by this checkpoint.
