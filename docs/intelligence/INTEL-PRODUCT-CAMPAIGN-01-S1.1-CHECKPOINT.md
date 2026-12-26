# INTEL-PRODUCT-CAMPAIGN-01-S1.1 checkpoint

Status: implementation and deterministic validation complete; awaiting independent review of the evidence-bearing commit
Parent segment: `INTEL-PRODUCT-CAMPAIGN-01-S1`
Engineering branch: `implementation/coastal-intelligence-product-campaign-1`
Production effect: none; no deployment, Worker/D1, schedule, notification, acquisition, or main-branch change was made.

## Scope and implementation

S1.1 hardened the nonproduction Signal Board contract over existing sources without adding acquisition or a durable schema.

- `b3e634723f739c49b7ea5ed75578239e7c17745e` — `Harden Signal Board quality diagnostics`.
- `ed85043f2e9febc410d378ccf79173fc932e96d1` — `Label degraded Signal Board cards`.
- `a4c49e85c1ff5bee435ffda0503410d688d1b8bc` — `Expose unavailable Signal Board card states`.
- Malformed whitespace/object numeric coercion now fails closed instead of becoming zero.
- Model, observation, tide, briefing, and alert transport errors are represented as degraded quality; model snapshot fallback cannot claim `SUPPORTED` after model transport failure.
- Observation/tide duplicate conflicts are surfaced as `MIXED EVIDENCE`; malformed-plus-conflicting feeds retain the contradiction.
- Fixed 24-hour comparison requires a current snapshot within the 45-minute freshness window; a fresh wrapper timestamp cannot mask a stale current snapshot.
- Partial live briefings can fall back to complete last-known-good briefing content while remaining degraded.
- Empty alerts are distinguishable from an alert feed that has not completed; official alert rendering is deterministic by event and URL.
- Degraded fallback cards explicitly render `Malformed`, `Future-dated`, `Stale`, or `Unavailable` rather than `Supported` or an ambiguous `Unknown` label.
- The rendered state badge and official-alert area are polite live regions, and the render path uses one fixed evaluation timestamp for all board windows.
- Portland thresholds remain exactly Minor `12.0`, Moderate `13.0`, Major `14.0` ft MLLW. Source roles, Camp Ellis RR9 meaning, and the no-local-impact boundary remain unchanged.

## Verification

- `node tests/signal_board_unit.mjs`: 27 Signal Board cases passed.
- `node --test tests/signal_board_unit.mjs tests/hazard_modes_unit.mjs tests/event_consolidation_unit.mjs tests/publication.test.mjs`: 4 files passed.
- Full `node --test tests/*.mjs alerts/test/*.test.mjs`: 289 tests passed.
- Full `python3 -m unittest discover -s tests -v`: 205 tests passed.
- JavaScript syntax checks and `git diff --check`: passed.
- `python3 scripts/build_validation_artifact.py dist`: assembled the validation artifact.
- `python3 scripts/verify_site_artifact.py dist`: required files, references, schemas, and critical data contracts passed.
- `PLAYWRIGHT_BROWSERS_PATH=/workspace/saco-coast-watch/.playwright-browsers SACOCAST_PYTHON=python3 bash scripts/validate-local.sh`: passed all deterministic suites, including map, tide/briefing, six responsive/accessibility viewports, weather alerts, Camp Ellis, Signal Board, EastCast, and push UI.
- Browser runtime: Playwright 1.62.0, managed Chromium `151.0.7922.34`.

## Browser evidence

The dedicated Signal Board smoke served the assembled `dist` artifact and exercised 1440px desktop and 390px mobile viewports. It checked supported rendering, source roles, Portland boundaries, no horizontal overflow, live-region attributes, and a browser-rendered malformed-observation transition to `LIMITED DATA` before restoring the supported fixture.

- [Desktop 1440px evidence](evidence/signal-board-1440.png) — SHA-256 `162d1df0ce575365442e16f5adb7d06c0be92acf9cea31eb301631011845b0df`.
- [Mobile 390px evidence](evidence/signal-board-390.png) — SHA-256 `82f799a0127a561f665d82df4a59fbf9bb0685e46869e1701149ed6cda6558fe`.

The evidence is deterministic fixture evidence, not live-production acceptance.

## Review and limitations

- A read-only independent audit identified seven concrete S1.1 risks; all high/medium findings were addressed in `b3e6347`, with regression coverage and full validation rerun.
- Final independent review of the evidence-bearing checkpoint commit is still required.
- This remains nonproduction. No live release, physical iPhone/PWA acceptance, Cloudflare, Worker/D1, notification, schedule, or new data acquisition was performed.
- The board remains a presentation contract over existing current/publication state; it does not implement Atlas/Ledger or local property, road, closure, routing, splashover, or overwash claims.

## Next action

Obtain independent fresh-context review of the evidence-bearing checkpoint commit. If it passes, hand the published branch, exact commits, evidence hashes, and limitations to the coordinator/owner. No production action is authorized by this checkpoint.
