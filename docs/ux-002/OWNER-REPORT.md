# UX-002 Owner Report

**Task:** UX-002 · Interactive Next-Generation Coastal Platform Design Alternatives  
**Branch:** `research/coastal-platform-ux`  
**Implementation checkpoint:** `8370670d211b6e0cfaab0a8e52c8028574da0f98`  
**Status:** Prototype checkpoint complete; owner review and direction selection pending  
**Production state:** unchanged; no merge, deploy, Worker/D1, schedule, subscriber or notification mutation

## Result

Three materially different, fully interactive prototypes are implemented under `ux-002/`:

- Signal Board — current-first operational console.
- Coastal Atlas — map and feature-list geographic intelligence.
- Evidence Ledger — time-oriented historical evidence surface.

The owner review package is [COMPARATIVE-EVALUATION.md](COMPARATIVE-EVALUATION.md). It recommends Signal Board as a possible default shell and a Signal + Atlas + Ledger hybrid as a possible direction, but makes no final selection.

## Data and state coverage

The prototypes load actual qualified development data from the inherited Campaign IV/coastal-intelligence artifacts: NOAA CO-OPS Portland observations and retained event rows, NWS GYX coastal-grid guidance, USGS Camp Ellis bounded source-native observations, MGS shoreline proxies, NWS marine-zone reference and the explicit unavailable alert, river and camera records. Data roles, timestamps, units, datum/scope and limitations stay visible.

All three alternatives expose current conditions, outlook, historical exploration, geographic intelligence, scientific visualization, monitoring preferences, provenance and uncertainty. State rehearsal controls cover stale, missing, map-failure and offline views. No missing value is changed to zero, and no unsupported beach, property, road, runup or inundation claim is made.

## Verification

`tests/ux002_browser.py` passed on 2026-12-12 with pinned Playwright Chromium v1234 and test-only axe-core 4.10.2:

- 320, 375, 390, 430, 768 and 1440 CSS-pixel viewport checks for all alternatives.
- No horizontal overflow.
- Core interaction scripts passed for each alternative.
- axe-core reported zero critical, serious or moderate violations on all three final initial views.
- Local load timing remained below 0.7 seconds per prototype in the final run.
- Full-page desktop and mobile captures are in `docs/ux-002/evidence/`.

Details and deferred manual gates are in [TEST-REPORT.md](TEST-REPORT.md). Physical iPhone Safari/VoiceOver and representative participant comprehension remain unverified and are not represented as complete.

## Review mechanism

The lab runs from the repository root with `python3 -m http.server 8765 --bind 0.0.0.0` and is available through the configured Cloud preview portal. It is a local/review artifact only and has no production connection.

## Owner decisions required

1. Select A, B, C or authorize a hybrid for the next integration task.
2. Confirm public location profiles and saved-location semantics.
3. Decide whether research-only scenarios belong in the first integrated experience.
4. Confirm camera retention/rights scope.
5. Approve physical-device and participant testing scope before any production-facing integration.
