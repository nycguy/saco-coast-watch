# SacoCast Phase 2 Coastal Intelligence Audit

Date: 2026-12-01  
Maintained source: `nycguy/saco-coast-watch`  
Audited baseline: `fe1599e52fe3d04e28f3de408cf8cba66d03c86b`

## Recovered baseline

The maintained public repository is the authoritative source. The private `SacoCast-source` repository was not used. The baseline already contained NOAA Portland observations and predictions, NOAA GoMOFS/OFS guidance, NWS alerts and forecasts, NDBC marine observations, fixed-window briefing/history, cameras, maps, alert subscriptions, and the first RR9 Camp Ellis feed added in commits `0aece75` through `fe1599e`.

`PROJECT_STATE.json` was stale: it referenced an older UI/UX branch and commit `9f247b5`, while `main` was already at `fe1599e`. Intervening Camp Ellis commits were inspected rather than resetting them. The live application confirmed the reported defect: the Camp Ellis card displayed `10.9 ft` at 4:00 PM ET while the live page was being viewed after 7:00 PM ET, because the renderer selected the maximum from all captured hours.

## RR9 source findings

The current NWS Gray product is `RR9GYX`, Hydro-Met Data Report Part 9, titled **Total Water Level Forecast**. The current product page and API sample were inspected on 2026-12-01.

| Item | Finding | Production consequence |
|---|---|---|
| Product source | NWS API `https://api.weather.gov/products/types/RR9/locations/GYX/latest`, with the public product page as human-readable evidence | Collector uses the API and preserves product ID, issuance, retrieval time and source URL |
| Available locations | The product contains multiple NWS Gray forecast locations, including Portland, Boothbay Harbor, Belfast, Camden and Camp Ellis. Camp Ellis is labeled `CAMP_ELLIS_SPLASHOVER` and `CAMP ELLIS ME - WAVE RUNUP SITE` | SacoCast extracts only the Camp Ellis block and does not imply bay-wide coverage |
| Forecast field | `HMIFEZ`, one total-water value per hour, `DIH1` | The parser preserves every valid hourly value and its timestamp |
| Units/datum | Header states all water levels are feet above Mean Lower Low Water (MLLW) | Camp Ellis values are not mixed with MSL, NAVD88, Portland flood thresholds or wave-height units |
| Time encoding | SHEF block supplies a month/day UTC start and hourly increment; product issuance is separately supplied by the API | Parser resolves the start near issuance and retains the full time series |
| Components | RR9 does not publish independent tide, surge, setup or runup columns for Camp Ellis | SacoCast does not construct a decomposition or add buoy wave height to total water level |
| Impact interpretation | NWS warns that the table is not valid for long-period swell events and that wave action can cause impacts before established flood-category levels; local resources contain impact matrices | The UI presents the series as official point guidance with limitations, not as measured beach conditions or property flooding |
| Coverage | Current sample provided 72 hourly values | UI now reports next 24-hour and next 72-hour maxima based on future valid hours |
| Missing conventions | Product text may omit the Camp Ellis block or contain unusable/missing tokens; the parser treats these as missing/unavailable, not zero | Source outages cannot become an all-clear |
| Historical editions | NWS product pages expose previous versions, but the public API is a latest-product endpoint | Durable history must capture editions when the scheduled pipeline runs; it must not claim a retrospective forecast that was never captured |

Authoritative references:

- NWS current RR9 product: <https://forecast.weather.gov/product.php?issuedby=GYX&product=RR9&site=LBF>
- NWS Gray coastal flooding resources: <https://www.weather.gov/erh/coastalflood?wfo=gyx>
- NWS product API: <https://api.weather.gov/products/types/RR9/locations/GYX/latest>

## Phase 2 implementation in this increment

- Runtime dashboard order now begins with current conditions and places official alerts after the current-condition and coastal-intelligence context.
- Camp Ellis peaks are calculated from future valid forecast hours at render time. Elapsed forecast values remain available in the chart but cannot become the next peak.
- The panel now shows next 24-hour and next 72-hour maxima, future peak timing, NWS issuance time, SacoCast check time, and a full 72-hour chart.
- Chart styling distinguishes elapsed forecast hours from upcoming hours and does not use green to imply safe coastal conditions.
- The source link uses understandable wording, while the RR9 technical product identity remains available in the limitations disclosure.
- A deliberately adversarial browser fixture contains a higher elapsed value than every future value. Unit and browser regression assertions require the future value to win.

## Requirements traceability at checkpoint

| Requirement area | Research complete | Source validated | Implemented | Tested | Deployed | Production verified | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| Recover prior assignment and audit maintained baseline | Yes | Yes | Yes | Yes | N/A | Yes | Complete for checkpoint |
| Current Conditions first at runtime | Yes | N/A | Yes | Yes | No | No | Awaiting release |
| Camp Ellis past-versus-future peak correction | Yes | Yes | Yes | Yes | No | No | Awaiting release |
| Camp Ellis issue, freshness and coverage disclosure | Yes | Yes | Yes | Yes | No | No | Awaiting release |
| RR9 full supported time series | Yes | Yes | Existing parser retained and reviewed | Yes | Existing release | Existing feed verified | Complete for current RR9 scope |
| Camp Ellis total-water visualization | Yes | Yes | Yes | Yes | No | No | Awaiting release |
| Tide, gauge, OFS, NDBC, NWS alert and fixed-window history feeds | Existing research | Yes | Existing baseline | 166 Python + 221 Node tests | Existing release | Existing live evidence | Existing capability, regression checked |
| Location-specific exposure comparison | Partial | Partial | No | No | No | No | Unsupported without validated location model; do not fabricate |
| Independent RR9 tide/surge/setup/runup decomposition | No, unavailable in RR9 | No | No | N/A | N/A | N/A | Blocked by source capability |
| Multi-beach property-level inundation/depth | No | No | No | N/A | N/A | N/A | Unsupported without validated elevation/model inputs |
| Historical RR9 archive backfill | Partial | Latest product only validated | No new backfill | Existing history tests | Existing capture | Existing captured history | Remaining work |
| Briefing integration of Camp Ellis series | Partial | Yes | Not yet | Existing briefing suite | No | No | Remaining work |
| Production artifact and live verification for this increment | Yes | N/A | Built validation artifact | Non-browser checks pass | No | No | Pending commit/release |

## Validation record

- Python suite: 166 tests passed.
- Node and alert suites: 221 tests passed.
- JavaScript syntax checks passed for changed modules.
- Assembled validation artifact passed `verify_site_artifact.py`.
- Managed Playwright browser smoke is currently blocked because the pinned Chromium 1234 binary is absent and the permitted CDN returned HTTP 403. No assertion was weakened. Live visual verification remains a release gate.

## Remaining exact actions

1. Complete the repository-local full validation in an environment with the managed Chromium binary or permitted browser download.
2. Commit the tested implementation and this audit/checkpoint to `main`.
3. Monitor the Pages workflow through completion and verify the published artifact and live desktop/iPhone layouts.
4. Integrate Camp Ellis future-window summaries into the fixed-window Coastal Briefing, retaining source distinctions.
5. Continue source research for USGS coastal-change guidance and location-specific exposure only where validated inputs and uncertainty support a production feature.
