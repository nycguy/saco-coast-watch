# SacoCast Coastal Intelligence Roadmap v2.6 proposal

This proposal replaces package-count prioritization with resident outcomes. It is not an accepted register change or implementation authorization.

## Release 0 | Baseline and convergence decision

Goal: establish one trustworthy product surface.

Work:

- Publish the exact screen-to-question/source matrix.
- Reconcile PROJECT_STATE code SHA and current main.
- Mark NG as design/prototype in product and artifact decisions, or remove it from the operational surface through a separately authorized implementation.
- Inventory every visible production claim, source role, time window, fallback and deep link.
- Select the exact quiet-day and storm replay fixtures already supported by the repository.

Exit evidence:

- Immutable matrix and baseline screenshots or DOM evidence.
- No duplicate active writer.
- Every visible headline claim has source, timestamp and scope.
- NG lifecycle decision is explicit.

Primary IDs: 001, 009, 026, proposed 033.

## Release 1 | Signal Board minimum useful release

Goal: a resident can answer current state, change and next window without assembling the dashboard.

Screen contract:

1. Now: measured state and freshness.
2. What changed: fixed past 24 hours and versus 24 hours ago.
3. Next window: next 24 hours and next 72 hours with exact Eastern time.
4. Why: separate drivers, not a composite black box.
5. Official: alert and product links.
6. Evidence: source, issue/retrieval/valid time, units/datum and limitation.
7. Explore: Atlas, Ledger, Sources and notification settings.

Acceptance:

- Existing production functions remain reachable.
- Observed, tide, model, alert, camera and forecast-point roles remain distinct.
- Missing, stale and conflict states show unknown or degraded, never an all-clear.
- Desktop/mobile rendered evidence passes existing required widths.
- Independent reviewer scores exact scenarios against answer keys.

Primary IDs: 010, 011, 012, 013, 014, 021, 027, 028.

## Release 2 | Atlas and Evidence Ledger integration

Goal: make local context and historical proof discoverable without putting research claims in the headline.

Atlas:

- official alert zones;
- camera locations and timestamps;
- qualified local observation and impact markers;
- regional gauge and offshore proxy labels;
- explicit unavailable state for unqualified geometry.

Ledger:

- event chronology;
- observed peaks and threshold episode category;
- forecast snapshots only when issue and valid identity is preserved;
- source gaps and capture coverage;
- links to compact evidence and methods.

Acceptance:

- No schematic flood polygons or road/property predictions.
- Portland thresholds remain station-specific.
- Each map marker and event summary has a source and time.
- Historical records separate captured coverage from full event duration.

Primary IDs: 007, 008, 016, 018, 019, 020.

## Release 3 | Qualified change and comparison intelligence

Goal: help users understand why the outlook changed and whether a prior event is genuinely comparable.

Work:

- forecast issue-cycle comparison;
- same-station anomaly context;
- explainable event similarity only where feature eligibility is complete;
- compound timing display without adding unlike physical variables;
- historical percentile context only with sample count and uncertainty.

Acceptance:

- no skill claim from summaries;
- no comparable-event result when required features are absent;
- no hindsight leakage;
- no unsupported local impact inference.

Primary IDs: 002, 003, 004, 005, 006, 015, 017.

## Release 4 | Notification and device qualification

Goal: notify only on qualified, material transitions.

Work:

- finish notification relevance and deduplication rules;
- keep source-specific failure boundaries;
- complete isolated Worker/D1 and frontend mocks;
- assembled artifact and security review;
- owner-controlled physical iPhone installation, closed/locked delivery, deep-link, preferences and deletion.

Acceptance:

- no live notification or subscriber change before explicit release authorization;
- no notification for research-only or stale/malformed inputs;
- one notification identity and one preference model.

Primary IDs: 023, 024, 031.

## Release 5 | Ongoing operational usefulness

Goal: prove that the product improves decisions over time.

Work:

- independent scenario corpus and answer keys;
- baseline-to-candidate time and correctness comparison;
- post-release defect/usefulness log;
- rollback and monitoring thresholds;
- owner review of whether additional local impact work is justified.

Acceptance:

- report actual sample count, applicable points, errors, false claims and median time;
- retain explicit shortfalls;
- no release called successful solely because build/tests pass.

Primary IDs: 029, 030, 032.

## Scientific and product gates

These gates apply across the roadmap:

- Portland minor, moderate and major remain 12, 13 and 14 ft MLLW for station 8418150 only.
- NWS alerts and official guidance remain authoritative source products.
- Camp Ellis forecast-point data remains source-native and is not a property-depth prediction.
- Offshore NDBC data is not shoreline or breaking-wave data.
- Research geometry is not an operational flood map.
- Missing, stale, malformed, conflicting or datum-incompatible sources fail closed for dependent claims.
- Fixed windows are past 24 hours, versus 24 hours ago, next 24 hours and next 72 hours.
- Eastern human time and UTC machine time remain separate.
- Online-first PWA is required; offline coastal data is not.
- Physical iPhone acceptance remains separate from browser emulation.

## Stop-build list

Do not advance these as product features without new evidence:

- replacement NG application;
- separate app identity;
- generic AI narrative generation;
- property, road safety or closure predictions;
- local flood-depth or splashover maps;
- composite score that obscures drivers;
- new model family without qualified inputs and validation;
- camera-derived impact claims;
- forecast accuracy or return-period claims with no eligible pairs.

## Proposed roadmap metrics

These are measurements to collect, not current claims:

- median time to identify current state and next key window;
- percentage of applicable scenario points correct;
- percentage of visible claims traceable to source, time and scope;
- false or unsupported claim count, target zero;
- stale, missing and conflict fixture handling, target 100 percent explicit;
- percentage of users who can reach official evidence within 30 seconds in review;
- production source freshness and degraded-state visibility;
- notification deduplication and expired-subscription handling after device qualification.


## Owner-approved amendment | Local Impact Evidence

Recorded 2026-12-26 ET. This amendment reflects owner-approved product direction from the INTEL-PRODUCT-REVIEW-01 review conversation. It is a planning and data-contract decision only. It does not authorize production, main-branch, notification, Worker/D1 or public raw-data changes.

The first local-impact capability will be data-gated and absent from the UI until real structured evidence exists. The initial data source is owner-curated chat-based reporting. The assistant will extract structured observations, ask for missing required fields and join available SacoCast captures.

The first objective is onset timing at a named location:

- preserve onset, peak and recovery times;
- use exact WGS84 coordinates and a provisional spatial radius;
- distinguish splashover, overwash, roadway flooding, standing water and erosion/debris;
- use Camp Ellis and Portland water-level or tide information together for the first simple rule;
- keep source-native values and references; do not make an unsupported datum conversion;
- allow one well-documented observation to establish a preliminary documented precedent;
- defer wind, wave and other conditional modifiers until more observations exist;
- produce conditional analogue statements about likely onset timing when current or forecast conditions resemble the documented precedent;
- keep raw reports, media and identities private;
- expose only reviewed compact derived evidence.

Initial candidate location:

- Eastern Ave corner;
- latitude 43.465036;
- longitude -70.381060;
- WGS84;
- provisional impact radius 15 feet.

This work is a future local-evidence package, not a reason to delay the Signal Board minimum useful release. It should be planned alongside the baseline and evidence-contract work, then activated when the first real report is available.

Suggested package treatment: expand INTEL-007, INTEL-008, INTEL-018 and INTEL-026 with the model and intake contract; do not create a public reporting UI in the initial phase.
