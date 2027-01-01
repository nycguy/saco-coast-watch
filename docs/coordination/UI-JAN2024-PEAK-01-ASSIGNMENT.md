# UI-JAN2024-PEAK-01: Show the January 2024 observed peak times in the production comparison

## Objective and authority
Owner request, 2027-01-01 ET: add the two historically documented peak times to the existing SacoCast section “How the Forecast Peak Compares with January 2024”. This is a bounded presentation-only request, not a change to the science, heights, thresholds, model, or forecast calculations. Owner requests eventual production delivery; the existing independent scope, candidate review, and release gates still apply.

## Baseline, scope and ownership
- Repository: nycguy/saco-coast-watch
- Verified main baseline: `2af26e823e09dbd81321a06dad6c8500954793e4` (2027-01-01); main’s old PROJECT_STATE code_sha is an ancestor, 97 commits behind; do not reset or replace later work. Inspect intervening commits and revalidate exact current main before implementation.
- Target branch: `implementation/jan2024-peak-times` (absent at scope preparation). Create only after admission; one writer/worktree, no conflicting branch or path writer. No implementation has been launched.
- Owner environment: Codex, GPT-5.6 Luna, included-only/no credits; reasoning effort adaptive. Coordinate with INTEL-015 and the product campaign to avoid duplicate or conflicting work; neither needs to be restarted for this isolated display change.
- Permitted implementation writes: `index.html`, `tests/tide_outlook_smoke.py`; only if needed for legibility, `css/app.css`; deterministic static regression test in `tests/test_frontend_architecture.py` if suitable. Task-specific report/resume record and PROJECT_STATE checkpoint on assigned branch only, following recovery instructions. No other application, data, deployment or workflow changes.

## Historical evidence and exact display
In the existing comparison tiles, show:
- January 10, 2024 · **8:36 AM EST**, observed Portland peak (13.83 ft MLLW according to Maine's March 2024 source; existing application uses rounded ≈13.80 ft and the comparison baseline 13.8; preserve both as-is in this times-only change).
- January 13, 2024 · **12:06 PM EST**, observed Portland peak (14.57 ft MLLW).

Sources:
- Maine Climate Council January 2024 resilience presentation, page 46, Portland total water level event chart: https://www.maine.gov/future/sites/maine.gov.future/files/2024-01/January%20Resilience%20MCC%20Meeting%20Slides.pdf#page=46 (8:36 am and 12:06 pm).
- Maine March 2024 STS highlights, page 28: https://www.maine.gov/future/sites/maine.gov.future/files/2024-03/STS%20Highlights%20Slides%203.14.24.pdf#page=28 (13.83 and 14.57 ft MLLW).
- NWS Gray record statement: https://www.weather.gov/gyx/PortlandRecordTide (January 13, 12:06 pm EST, 14.57 ft MLLW).
- NOAA CO-OPS inundation history station 8418150: https://tidesandcurrents.noaa.gov/inundationdb/inundation.html?id=8418150 (observed historical peaks).
- NOAA Camp Ellis station datums: https://tidesandcurrents.noaa.gov/datums.html?id=8418606 (Camp Ellis local exact observed peaks not established here).

These are Portland gauge observations (station 8418150), not Camp Ellis observed peak times, forecast issue times, or property impact times. Keep the existing station context prominent and times readable even when forecast data are missing; use a semantic time element with offsets `2024-01-10T08:36:00-05:00` and `2024-01-13T12:06:00-05:00` if practical. Prefer adding text inside the existing date labels, with wrapping that does not crowd the heights on mobile. Do not change `js/config.js` JAN2024 values or `js/water-levels.js` calculations. Do not broaden changes to other historical cards or modify local impact statements.

## Acceptance
1. Static deterministic test proves the exact times, dates, and station attribution in the intended comparison section and preserves displayed heights.
2. Update tide outlook browser regression to assert both historical times are visible and associated with the proper dates/heights for available NOAA model guidance and unavailable/missing forecast guidance (use existing mock/test fixture patterns). Verify no new overflow, clipping or ambiguous forecast vs historical times on desktop and at iPhone viewport width; preserve forecast delta behavior, including the no-guidance state.
3. Run `bash scripts/validate-local.sh` (unit, integration, syntax, assembled deployment artifact, browser smoke); preserve the repository’s standard requirements and report exact commands, pass/fail/skips, and screenshots or equivalent rendered evidence. No live push notification test.
4. Publish exact candidate SHA, test results and evidence, source links, path ownership, next step, and recovery checkpoint. Independent reviewer checks source facts, no calculation or scope changes, rendered desktop/mobile and tests against exact candidate. Stop on any scope, scientific, budget, concurrency or environment uncertainty.
5. After separate required release approval and successful independent acceptance, integrate the exact reviewed change into current main without disturbing concurrent commits; confirm GitHub Actions (Refresh coastal data and release application), assembled artifact validation, Pages deployment and live SacoCast comparison tiles. Verify live desktop and mobile layouts and exact times in both model states as applicable. No Worker/D1, schedule, subscribers, private reports, paid resources or other production services changed. No claim of release before evidence.

## Admission and next step
Proposed scope, independent regular GPT-6.2 Chat review required, then verify designated Codex model, included usage, exclusive writer/worktree, fresh baseline, assignment/admission intent and applicable controller or owner-authorized manual route. No production or implementation changes are authorized by registration alone. Use no paid fallback. Do not equate this narrow presentation request with the larger INTEL-015 storm similarity project.
