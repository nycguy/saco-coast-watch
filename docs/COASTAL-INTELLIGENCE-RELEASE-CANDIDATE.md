# Coastal intelligence release candidate

Date: 2026-12-11  
Branch: `codex/coastal-intelligence-release-candidate`  
Release-candidate commit: `d01093fd`  
Production baseline reviewed: `bd2402c5986ec912743436f06ba32ed026f49992`

## Executive summary

This candidate adds a source-aware coastal intelligence layer without creating
an unsupported beach-wave or composite-risk model. It combines the existing
NDBC 44007 offshore observation, NWS Coastal York regional surf guidance and
NWS Gray Camp Ellis RR9 point forecast into clearly labelled 24-hour and
72-hour views. It adds a deterministic driver-coincidence timeline and
qualitative geographic comparisons for the ten requested locations.

The production application and independent data-delivery path were not
deployed or altered by this candidate. The final operational acceptance cohort
remains active; its earliest completion is 2026-12-13 02:00:52 UTC.

## Product review and recovered plan

The recovered product design, improvement matrix, coastal-intelligence research,
Phase 2 audit, reliability report and current production source were reviewed.
The following recommendations were already implemented before this branch:

- Current Conditions is first substantive content and fixed-window briefing
  comparisons do not depend on a visitor's last use.
- Camp Ellis RR9 is point-specific, future-window filtered, labelled in ft
  MLLW, and disclosed as total water rather than decomposed surge, tide,
  setup, runup or breaking-wave height.
- Portland gauge thresholds remain 12.0/13.0/14.0 ft MLLW and are not applied
  to Camp Ellis or other beaches.
- Independent data delivery, whole-publication integrity checks, LKG fallback,
  stale/missing-source states, PWA reduced-motion behavior and the existing
  historical/camera architecture are preserved.
- Responsive/accessibility coverage already tests 320, 375, 390, 430, 768
  and 1440 CSS-pixel layouts, disclosures, focus behavior and reduced motion.

The outstanding high-value gap was interpretation across wave observations,
coastal drivers and locations. This candidate addresses that gap incrementally.

## What Users Will Notice in the Next Release

- A new “Waves, Exposure & Impact Windows” section follows the Camp Ellis
  forecast and keeps offshore, regional and point-specific products separate.
- The section shows the latest significant wave height, reported periods,
  incoming direction and a relative offshore energy proxy when available.
- Next-24-hour and next-72-hour cards show only supported future values; an
  elapsed RR9 value cannot become a future peak.
- “When Drivers Coincide” identifies overlapping available drivers without
  publishing a composite risk score.
- A compact comparison disclosure covers Camp Ellis, Ferry Beach, Bay View
  Beach, Kinney Shores, Ocean Park, Old Orchard Beach, Pine Point,
  Scarborough Beach, Higgins Beach and Hampton Beach, New Hampshire.
- Missing, stale or malformed input is shown as unavailable or qualified, not
  as zero risk or an all-clear.

## Technical design and rejected alternatives

The selected approach is a deterministic build step over the existing
published snapshots. `scripts/build_coastal_intelligence.py` produces schema 1
and `js/coastal-intelligence.js` renders it. The workflow validates and
publishes the new dataset alongside the existing immutable data bundle. No
new runtime service, database, paid API, map tile service or AI dependency is
introduced.

Rejected for this release:

- A beach-specific breaking-wave forecast from NDBC 44007: the buoy is
  offshore and cannot support individual beach breaking-wave heights.
- A numeric exposure or hazard score: the candidate lacks validated
  nearshore bathymetry, beach profiles, refraction, runup and location-level
  calibration.
- Applying Portland flood thresholds to Camp Ellis or another location: the
  datum and gauge context differ.
- A new WaveWatch III/NWPS endpoint: a stable, machine-readable endpoint and
  local coverage contract were not verified during this increment.
- USGS Total Water Level/Coastal Change Forecast integration: coverage and
  operational endpoint suitability for the requested locations were not
  sufficiently verified; no proxy is presented as official guidance.
- A new mapping layer: the existing map remains useful for current
  geography, while unvalidated hazard polygons would add visual authority
  without defensible location-level meaning.

## Data-source validation

| Source | Candidate use | Validation and limitation |
| --- | --- | --- |
| NOAA NDBC station 44007 | Offshore significant wave height, dominant/average period and direction | `realtime2/44007.txt` returned HTTP 200 and a valid NDBC header during source inspection. It is offshore observation, not beach breaking-wave measurement. |
| NWS Gray Coastal York Surf Zone Forecast | Regional surf-height context | Existing collector and public product are retained. Exact hourly timing and beach-specific values are not invented. |
| NWS Gray RR9 at Camp Ellis | Point-specific total-water forecast in ft MLLW | Existing source is retained. Future 24/72-hour filtering excludes elapsed values. It does not provide component decomposition. |
| NOAA CO-OPS | Existing Portland observations and astronomical predictions | Existing gauge/datum contract remains unchanged; Portland thresholds are not transferred. |
| Maine Geological Survey | Camp Ellis jetty, river-mouth and coastal-process context | Used as qualitative scientific context, not as a quantitative runup model. |
| Maine Geological Survey beach mapping FAQ | Beach-profile and mapping limitations | Supports the decision to avoid unsupported beach-specific scores. |

The NDBC source was reachable; the NWS product path has previously shown
intermittent upstream errors and is represented with explicit source status.
WaveWatch III/NWPS and USGS TWL were investigated but not promoted to user
data without a verified endpoint/coverage contract.

## Scientific boundaries

The energy value is a relative offshore proxy proportional to significant wave
height squared times a reported period. It is not a measured nearshore energy
flux, wave setup, runup or impact estimate. The ten location profiles explain
why orientation, period, bathymetry, slope, jetties/headlands, tide, surge,
setup and runup can produce different outcomes; they do not assign heights,
depths, ratings or exposure scores.

The timeline reports coincident available drivers. “Multiple drivers overlap”
is an interpretation of timing, not a probability, severity score or
beach-specific impact forecast. Missing data never reduces the apparent risk.
Observations, predictions, official forecasts, model guidance, derived proxy
values and qualitative context remain labelled separately.

## Prioritized backlog

| Priority | Work | User value | Feasibility / complexity | Dependencies | Regression risk | Status |
| --- | --- | --- | --- | --- | --- | --- |
| P0 | Preserve the active reliability cohort and independently verify its final acceptance | Protects trust in current delivery | Low / operational | `ops-validation` evidence after 72 actual hours | High if production is changed early | In progress; no deployment |
| P1 | Source-aware wave intelligence and fixed forecast windows | Answers “what is offshore and what is ahead?” without misleading beach claims | High / medium | Existing wind, hazards and RR9 snapshots | Medium | Implemented in candidate |
| P1 | Qualitative ten-location coastal comparison | Explains geographic differences without fabricated scores | High / low | MGS/NOAA context and explicit limitations | Low | Implemented in candidate |
| P1 | Driver-coincidence timeline | Identifies consequential timing without composite scoring | Medium / medium | Existing hazard windows and source statuses | Medium | Implemented in candidate |
| P2 | Validated nearshore model or official location-level guidance | Could support quantitative beach comparisons | Unknown / high | Verified NWPS/WW3/TWL coverage, bathymetry, profiles and calibration | High | Research only |
| P2 | Historical wave and water-level event comparison expansion | Adds context for upcoming conditions | Medium / high | Durable captures and comparable provenance | Medium | Existing architecture retained; next increment |
| P3 | Map overlays for validated wave points and official hazard areas | Improves spatial understanding | Medium / medium | Stable public layers and performance budget | Medium | Not added; requires source validation |
| P3 | Physical iPhone/VoiceOver validation | Verifies Safari-specific safe-area and spoken interaction | Medium / low | Owner device access | Low | Outstanding manual check |

## Requirements traceability

| Requirement area | Candidate evidence | Result |
| --- | --- | --- |
| Wave observations and periods | `build_coastal_intelligence.py`, source-aware UI, NDBC fixture tests | Implemented with offshore qualification |
| 24/72-hour wave/coastal windows | `forecast_windows`, fixed future-time tests | Implemented where source data supports it |
| Ten requested locations | Schema validation and exact-location tests | Implemented qualitatively |
| Hampton versus Saco Bay explanation | `comparison.hampton_vs_saco_bay` and UI | Implemented qualitatively; no fabricated metrics |
| Coastal impact timeline | `impact_timeline` and driver tests | Implemented as coincidence, not score |
| Missing/stale/malformed data | Builder tests and visible unavailable states | Implemented |
| Scientific distinctions and thresholds | Methodology fields, source labels and disclosure | Implemented |
| Independent delivery and $0 recurring cost | Existing publication path extended by one dataset; no paid dependency | Preserved in candidate |
| Mobile/accessibility | Pinned Chromium smoke at 390 and 1440 plus existing responsive suite | Simulated browser verification passed; physical iPhone remains open |
| Production acceptance | No deployment while cohort is active | Not yet eligible |

## Test and screenshot evidence

The full local validation script completed successfully, including Python,
Node/Worker, syntax, assembled-artifact and local Chromium smoke stages. The
candidate-specific and relevant regression suites passed:

- Python: 198 tests.
- Node/Worker: 31 tests.
- Coastal intelligence smoke: 390px and 1440px, source labels, timeline,
  ten-location comparison and horizontal-overflow checks.
- Existing Camp Ellis, tide/briefing, weather-alert and responsive/accessibility
  smoke tests passed.
- Artifact manifest verification includes the new schema-1 dataset.

These are simulated iPhone-sized Chromium checks, not physical iPhone Safari
or VoiceOver testing.

Screenshots captured from the assembled local artifact:

- [Mobile 390px screenshot](/tmp/sacocast-coastal-intelligence/coastal-intelligence-390.png)
- [Desktop 1440px screenshot](/tmp/sacocast-coastal-intelligence/coastal-intelligence-1440.png)

## Release readiness and exact next actions

Readiness: **release candidate committed; production deployment blocked by the
active acceptance cohort**.

1. After 2026-12-13 02:00:52 UTC, inspect the live `ops-validation` record,
   including `assessment`, `workflow_metrics`, `cohort_history`, source
   limitations and every failed/missing/cancelled outcome.
2. If and only if all acceptance criteria pass, reconcile this branch with
   the then-current `main` and rerun the complete relevant test and browser
   suites.
3. Confirm the release asset/cache version and candidate data manifest before
   any Pages workflow is started.
4. Merge or fast-forward the validated candidate according to the repository
   release procedure, monitor GitHub Actions to completion, and verify the
   assembled artifact and live production dashboard at desktop and mobile
   sizes.
5. Verify the new data source URLs and freshness, the independent
   `data-delivery` revision, routine refresh independence from Pages, and zero
   added recurring cost. Preserve all prior evidence.

No manual refresh, Worker deployment, notification, schedule change or
production Pages deployment is authorized by this checkpoint.

## Cost and remaining limitations

The candidate adds no recurring infrastructure, hosting, storage, processing,
monitoring or API subscription cost. It does add a small derived dataset to
the existing publication bundle. Quantitative beach-specific modeling,
official TWL/NWPS/WW3 integration, validated historical wave comparisons,
physical iPhone safe-area/VoiceOver verification and the final 72-hour
acceptance decision remain outstanding.
