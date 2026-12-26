# INTEL-PRODUCT-CAMPAIGN-01-S2 checkpoint

Status: complete for the permitted nonproduction S2 segment; independently reviewed.

## Baseline and branch

- Repository: `nycguy/saco-coast-watch`
- Engineering branch: `implementation/coastal-intelligence-product-campaign-1`
- Coordination baseline: `9e3505aea2d684f8bf56b9585150bdb1b14e1ada`
- Prior engineering baseline: `e4b25c0`
- S2 implementation commit: `cf93c46e7cde905e86c39bacd625127736817626`
- S2 review-fix commit: `04759f579de279f9b2553e67d4beac73a19d43ec`

## Delivered

S2 adds a deterministic, test-only Signal Board Replay Lab. The fixture matrix has 12 anchored scenarios covering supported data, stale/malformed/future observations, empty and failed model inputs, contradictory model rows, pending alerts, partial last-known-good delivery, stale and missing snapshot timestamps, and the exact Portland Minor Flood threshold boundary. Independent review found no production defect or scope violation; its two coverage findings were closed in `04759f5`.

The replay contract exercises fixed 24-hour comparison data and excludes elapsed forecast values from the fixed next-24-hour and next-72-hour windows. Source roles remain explicit: Portland gauge observation, astronomical tide, operational model, NWS forecast, NWS alert, captured history, and anecdotal context. The candidate retains the 12/13/14 ft MLLW Portland threshold semantics and does not add local-impact or splashover claims.

## Changed files

- `scripts/replay_signal_board.mjs` — deterministic fixture runner and JSON summary.
- `tests/fixtures/signal_board_replay.json` — 12-scenario replay matrix.
- `tests/replay_signal_board_unit.mjs` — Node contract gate.
- `tests/signal_board_replay_smoke.py` — assembled-artifact mobile replay, keyboard disclosure, overflow, quality, provenance, and screenshot evidence gate.
- `tests/test_signal_board_replay_boundary.py` — test-only fixture/artifact-boundary gate.
- `js/signal-board.js` — optional render anchor for deterministic browser replay; live calls still default to `Date.now()`.
- `scripts/validate-local.sh` — includes the replay browser gate.
- `docs/intelligence/evidence/replay/*.png` — three mobile replay evidence captures.

## Evidence

- Replay CLI: `12 scenarios passed`, with exact fixed comparison delta/baseline/current timestamps and exact 24/72-hour peak values/timestamps asserted for the supported baseline.
- Node contract: `294 tests passed` in the full Node run.
- Python contract: `206 tests passed`.
- Artifact: `build_validation_artifact.py dist` and `verify_site_artifact.py dist` passed.
- Browser replay: all 12 scenarios passed in Chromium 156.0.8078.79 at mobile 390x900, including injected last-known-good delivery, keyboard opening of the evidence disclosure, six quality rows, provenance timestamps, and no horizontal overflow.
- Full local gate: `SACOCAST_BROWSER_EXECUTABLE=/usr/bin/chromium bash scripts/validate-local.sh` passed, including desktop/mobile map, tide/briefing, responsive/accessibility, alerts, Camp Ellis, Signal Board, replay, EastCast, and push UI smoke suites.

Replay evidence hashes:

```text
f3280d3d9b7a0109f86762725b4bffc0effcd3e9fcc3b6be8b4adceba224aee9  docs/intelligence/evidence/replay/contradictory-model-mobile.png
b629f3359ecd4f6f00f293e553539198008020455dbf4647a6293fcc1a84d03a  docs/intelligence/evidence/replay/model-transport-failure-mobile.png
c9200851fa248ab8ce1057cea6e7eb3e5b032e368dc567ebea1ce550e5845e8f  docs/intelligence/evidence/replay/supported-baseline-mobile.png
```

## Scope and limitations

This remains a nonproduction candidate. It does not change the Worker, D1, deployment workflows, schedules, notifications, data acquisition, private raw reports, local-impact/splashover UI, Atlas, Ledger, or the broad NG rewrite. The replay lab uses fixed fixtures and does not claim live-source correctness or replace production monitoring.

## Independent review and next action

Review of `cf93c46e7cde905e86c39bacd625127736817626` and `04759f5` passed with no production defect or scope violation. The reviewer’s medium finding (browser replay did not exercise partial LKG) and low finding (fixture did not assert exact window values) were fixed and reverified.

Next action: begin a separately scoped S3 task after coordination review. This S2 handoff is bounded to the nonproduction candidate and does not authorize deployment or any excluded Worker/D1, schedule, notification, acquisition, local-impact, Atlas, Ledger, or broad NG work.
