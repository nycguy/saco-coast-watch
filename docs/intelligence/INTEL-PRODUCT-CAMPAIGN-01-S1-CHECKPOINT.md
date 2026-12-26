# INTEL-PRODUCT-CAMPAIGN-01-S1 checkpoint

Status: implementation, validation, and independent review complete; production gates remain closed
Task: `INTEL-PRODUCT-CAMPAIGN-01-S1`  
Engineering branch: `implementation/coastal-intelligence-product-campaign-1`  
Production effect: none; no deployment, Worker/D1, schedule, notification, acquisition, or main-branch change was made.

## Baseline and isolation

- Coordination ref: `ops/project-coordination` at requested commit `9e3505aea2d684f8bf56b9585150bdb1b14e1ada`.
- Assignment: `docs/coordination/INTEL-PRODUCT-CAMPAIGN-01-S1-ASSIGNMENT.md` (blob `5a98b87552bee8ef7bc7496116179d7e2ecc8af4`).
- Remote current `main`: `d5a55a59ab7872b186f785ace5118bce7c876465`.
- GitHub compare confirmed local starting `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a` was an exact ancestor of current `main`; the 22 intervening commits touched 13 files. Those files were synchronized before implementation in `56c2146` (tree content baseline equal to current `main`).
- Candidate implementation commit: `c492063f7f33860e72add920ba90b72791330223`.
- Worktree remained `/workspace/saco-coast-watch`; the engineering branch was created locally and no unrelated worktree changes were present.

The first independent review of `5d83964775196d404c6cb3e7de930c7fad20e0aa` blocked the candidate on GeoJSON alert normalization, alert transport failure handling, stale/malformed fail-closed behavior, strict future-window bounds, production decoder contradiction visibility, LKG labeling, and missing durable evidence. The code findings were fixed in `c492063f7f33860e72add920ba90b72791330223`; the evidence gate is being completed in the checkpoint commit that contains this file.

## Independent review

Fresh-context independent review of exact evidence-bearing commit `d3baffc541dc553f7b4a134eff09326ff23051c3` returned `PASS`. The reviewer confirmed the tracked checkpoint and screenshot hashes, candidate SHA, focused/full test evidence, artifact checks, and desktop/mobile Chromium evidence. No S1 acceptance gates remain; production deployment and physical-device acceptance remain out of scope.

## Implementation

- Added pure `js/signal-board.js` contract and renderer.
- Added a compact Signal Board candidate section to `index.html`, wired through the existing `js/app.js` render path, and added responsive styles in `css/app.css`.
- The board consumes existing in-memory `state.briefing`, `state.obs`, `state.model`, `state.pred`, and `state.alerts`; it performs no network calls and adds no acquisition path.
- Claim/source trace:
  - Current value: NOAA Portland gauge observation, with freshness and stale/future handling.
  - Tide driver: NOAA astronomical tide prediction, kept separate from observations and model guidance.
  - Forecast windows: NOAA operational model rows limited to `at..at+24h` and `at..at+72h`; elapsed rows are excluded.
  - Fixed change: `forecast_change_24h.comparison` captured baseline near `at-24h`; visitor-open time is not used.
  - Alerts: NWS official alert rows and HTTPS links, kept separate from derived guidance.
  - Historical and anecdotal roles are explicitly labeled; anecdotal/context evidence never determines status.
- States are `SUPPORTED`, `MIXED EVIDENCE`, `LIMITED DATA`, and `UNKNOWN`. Missing, stale, malformed, future-dated, contradictory and last-known-good cases fail closed or are labeled rather than converted to an all-clear.
- Portland threshold boundaries remain exactly Minor `12.0`, Moderate `13.0`, Major `14.0` ft MLLW.
- Camp Ellis RR9 meaning remains source-native and is disclosed as outside the Portland threshold/local-impact contract. Local property, road, closure, routing, splashover and overwash claims are explicitly outside this candidate.

## Verification

All commands below passed on the candidate tree unless stated otherwise.

- `node --test tests/signal_board_unit.mjs`: 16 Signal Board cases passed.
- `node --test tests/signal_board_unit.mjs tests/hazard_modes_unit.mjs tests/event_consolidation_unit.mjs tests/publication.test.mjs`: 4 files passed.
- `python3 -m unittest discover -s tests -v`: 205 Python tests passed.
- `node --test tests/*.mjs alerts/test/*.test.mjs`: 273 Node tests passed.
- `for file in js/*.js js/*.mjs alerts/src/*.mjs; do node --check "$file"; done; node --check push-sw.js`: passed.
- `python3 scripts/build_validation_artifact.py dist`: assembled `dist` validation artifact; generated feeds are test-only placeholders.
- `python3 scripts/verify_site_artifact.py dist`: required files, references, JSON schemas and critical data contracts valid.
- `PLAYWRIGHT_BROWSERS_PATH=/workspace/saco-coast-watch/.playwright-browsers SACOCAST_PYTHON=python3 bash scripts/validate-local.sh`: full prescribed validation passed, including 205 Python tests, 273 Node tests, syntax, artifact verification, map, tide/briefing, responsive/accessibility, weather-alert, Camp Ellis, Signal Board, EastCast and mocked push browser suites. Browser: Playwright 1.62.0, Chromium 151.0.7922.34.

The configured port `8765` initially could not bind inside the restricted sandbox; the full validation was rerun with the approved managed execution context and passed. The candidate smoke was also run on local port `3000`.

## Browser evidence

The dedicated smoke test ran with deterministic fixtures at 1440px desktop and 390px iPhone-sized mobile viewports. It checked `SUPPORTED` rendering, driver/source-role presence, boundary disclosure, official-alert area, and no horizontal overflow.

- [Desktop 1440px evidence](evidence/signal-board-1440.png) — SHA-256 `7911ff502a9cbfd6e0e406d4ed488d81248ba26b76427a01a8f97b52877507ba`.
- [Mobile 390px evidence](evidence/signal-board-390.png) — SHA-256 `e7b268b94ab67c6770b41edd1218840186be56880ec9078a5a991a7d43a2f6d9`.
- Evidence is from the deterministic fixture in `tests/signal_board_smoke.py`, not live production data. The latest full validation also passed the same Signal Board desktop/mobile suite on Chromium 151.0.7922.34.

## Known limitations and rollback

- This is a nonproduction candidate only. It has not been deployed or tested against a live production release, and no production acceptance is implied.
- No physical iPhone Home Screen/PWA acceptance was performed.
- The board is a browser presentation contract over existing published/current state; it does not add a new durable data schema or historical archive acquisition.
- Independent review passed on `d3baffc541dc553f7b4a134eff09326ff23051c3`.
- Rollback is the branch-local revert of `c492063f7f33860e72add920ba90b72791330223`; the synchronized baseline commit `56c2146` preserves the current-main tree used for this segment.

## Next action

Hand the exact published engineering branch, commits, evidence, and limitations to the coordinator/owner for disposition. No production action is authorized by this checkpoint.
