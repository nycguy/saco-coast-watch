# INTEL-PRODUCT-REVIEW-01 | Product, science, architecture and roadmap reassessment

Review date: 2026-12-26 ET  
Assignment checkpoint: 4b9551fe52e2a55b6a0fd4720eb3de6185a806fe  
Review lane: ChatGPT Work, review/planning only  
Production or implementation authorization: none

## Executive decision

SacoCast should remain one online-first iPhone PWA with distinct, clearly named experiences inside the same application:

- Signal Board: current state, what changed, next important window, source health and official actions.
- Coastal Atlas: geographic context, qualified alert zones, cameras and documented local evidence.
- Evidence Ledger: historical events, source timestamps, observations, forecast snapshots, uncertainty and reproducibility.

The current production dashboard is the operational base. The NG surface should not replace it, become the default route, or be maintained as a second public product in its current state. NG has useful visual and information-architecture ideas, especially the concise headline, evidence trail and decision-tool grouping, but its public rendering is a stale release-candidate prototype and is materially less trustworthy than production.

The recommended path is convergence, not a fork: adopt selected NG interaction and hierarchy patterns inside the production application, backed by the mature production data delivery, source labels, fixed-window briefing, historical capture, fallback and notification boundaries. Keep research-only geometry, local impact modeling and unvalidated predictions behind an explicit research/evidence surface.

## What was inspected

### Durable repository evidence

- Coordination checkpoint and assignment: 4b9551fe52e2a55b6a0fd4720eb3de6185a806fe.
- Main production branch at review: d5a55a59ab7872b186f785ace5118bce7c876465.
- AGENTS.md, PROJECT_STATE.json, README.md, Software Development Approach v2.5, the INTEL roadmap and umbrella assignments.
- Actual production frontend modules, data publication workflow, PWA manifest, browser tests and deployment contracts.
- Actual NG files under ui-prototype/, including its HTML, JavaScript, stylesheet and camera adapter.
- Existing ENG, SCI, DATA, FCST, STORM, GIS, QA and NOTIFY coordination records. No prior INTEL product-review report was found under the requested output directory.

### Live product evidence

Observed in the public browser on 2026-12-26 at approximately 08:19 ET:

- Production: https://nycguy.github.io/saco-coast-watch/
- NG prototype: https://nycguy.github.io/saco-coast-watch/ui-prototype/

The production page exposed current-looking, individually labelled source and retrieval times, a Portland reference gauge, next-24-hour impact timeline, NOAA guidance through the next 72 hours, Camp Ellis total-water guidance, fixed 24-hour/72-hour briefing, official alerts, Ferry Beach live/archive imagery, offshore NDBC observations, and recent event history.

The NG page was reachable but displayed “Feeds generated 2186 min ago”, an NDBC wave observation “2230 min ago”, “No high-water windows are available”, four generic “Official NWS alert” placeholders, a stale alert-feed time, and a temporary camera-history fallback. Those are visible product-state defects, not merely documentation differences. The NG route is therefore not a production replacement candidate.

### Important state caveat

PROJECT_STATE.json on main reports a code_sha of ee8a53bce7bad0bad4b38a04319c863094316237, while the inspected main branch is d5a55a59ab7872b186f785ace5118bce7c876465. This is a checkpoint/state reconciliation defect. It does not invalidate the live observations, but any future engineering admission must refresh and reconcile this mismatch before using PROJECT_STATE as a release baseline.

## Maturity classification

This report uses the following terms:

- Implemented: code and tests exist in the repository.
- Published: a public route or artifact serves the capability.
- Operationally evidenced: live or hosted evidence demonstrates current operation under a stated scope.
- Prototype: visible design or code exists, but data freshness, completeness, or release gates are not met.
- Planned: coordination record only.
- Blocked: a stated scientific, device, authorization, rights, or infrastructure gate prevents operational use.

Passing a unit test or finding a file on main does not upgrade a feature to operationally evidenced.

## Does SacoCast deliver useful decision support today?

Yes, but within a narrower boundary than the program language sometimes implies.

The current product can help a resident answer:

1. Is there an official coastal, marine, wind or related hazard product to read now?
2. What is the latest measured Portland water level, and how does it compare with the astronomical tide?
3. What is the highest captured NOAA water-level guidance in the next 24 or 72 hours?
4. When is the next important high-water or forecast window?
5. What has changed over the fixed past 24 hours and versus the prior reference window?
6. What measured offshore wind/wave context and nearby weather observations are available?
7. What does the Ferry Beach camera show, and what event imagery was captured?
8. What does the historical event record show, and how much of an event did SacoCast actually capture?

That is real coastal decision support. It is most useful for deciding when to look again, whether to read the official alert, whether conditions are becoming more consequential, and whether to delay or prepare for a coastal outing.

It does not yet reliably answer:

- Will a particular Saco road be passable?
- Will a specific property flood, and when?
- What local wave runup or splashover depth will occur?
- Which local access point should be closed?
- How accurate is a particular forecast for Saco Bay?
- Whether the absence of a feed means conditions are safe.
- Whether a local impact is occurring when the only evidence is a regional Portland gauge or an offshore buoy.

Those questions remain scientifically gated and must not be implied by a richer map or more precise-looking score.

## Operational usefulness by resident scenario

| Scenario | Current value | Evidence boundary | Highest-value next improvement |
|---|---|---|---|
| Routine day | Moderate | Weather, tide, measured gauge and buoy context are available; many panels compete for attention | A concise normal-state card with next high tide, current freshness and no unnecessary storm framing |
| Approaching storm | Good for regional awareness | Official alerts, NOAA guidance, NWS hourly guidance, Camp Ellis guidance and event focus are useful | Make the primary decision window and change-versus-24-hours comparison easier to locate |
| Peak conditions | Moderate to good | Official products, gauge threshold context, buoy observations and cameras provide corroboration | Separate regional gauge severity from local impact; show source age and conflicts above the fold |
| Recovery | Moderate | Captured event history and Ferry Beach frames support retrospective understanding | Add a compact recovery summary: observed peak, time above threshold, source gaps and what was actually captured |
| Road/access concern | Low | No qualified local road-impact prediction or closure evidence is available | Do not add a road map until exposure, datum, impact and validation gates pass; link official/local sources instead |
| Oceanfront exposure | Low to moderate | Camera, tide, offshore wave and official guidance provide context | Present evidence as context, not property safety; add local evidence only after qualification |
| Notifications | Partial | Worker/D1, push UI and mocked tests exist; physical iPhone and final production gates remain open | Finish source-qualified event contracts and physical-device acceptance before broadening alert classes |

## Key findings

### More panels do not equal more intelligence

The production app contains substantially more operational evidence than the NG route. The problem is now prioritization and interpretation, not a lack of panels. The first screen should answer the resident's immediate question within seconds, then offer evidence on demand. A second dashboard with a different hierarchy increases cognitive load and creates the risk that stale NG data is mistaken for current production data.

### NG currently weakens trust when viewed as a product

The public NG route is included in the production artifact, but its observed state is stale and incomplete. It uses source-backed language while showing stale generated times and generic alert placeholders. The prototype itself correctly labels some limitations, but a resident should not need to understand that it is a prototype. NG must be treated as a design candidate, not as a second product.

### Production already contains the strongest decision primitives

The production app has the important primitives the roadmap should preserve:

- current observation separated from astronomical prediction and model guidance;
- Portland 12/13/14 ft MLLW thresholds with station scope;
- fixed 24-hour, next-24-hour and next-72-hour windows;
- source-specific retrieval/valid times and degraded-state messaging;
- official alert links;
- Camp Ellis forecast-point guidance clearly labelled as forecast, not observation or property depth;
- event lifecycle and captured history;
- camera imagery explicitly labelled visual context;
- last-known-good and independent data-delivery fallback;
- tested PWA and push boundaries.

The next product phase should improve the order, wording and evidence trace, not discard these components.

### Event language needs a stronger claim boundary

The live production page used a derived Coastal Storm focus with significant local impact potential while also stating that official NWS/NHC products remain authoritative. This can be useful as a navigation cue, but it is not an official local impact forecast. Derived labels should say exactly what triggered them, whether the trigger is regional or local, and what is unknown. A generic impact rating must not be allowed to read as a property or road prediction.

### Historical intelligence is valuable only when the archive is explicit

Captured event history is a differentiator, but it is not the same as a complete storm history. The product already discloses capture coverage. Preserve that language. Forecast skill remains unavailable where eligible as-issued forecast/observation pairs are absent; no accuracy, return-period or probability claims should be added to make the history feel more predictive.

### The roadmap is too package-oriented

Thirty-two packages are useful as an inventory, but they encourage feature completion rather than decision improvement. The revised order groups them into product outcomes and has each release prove a small set of resident questions. Science and notification gates remain dependencies, not reasons to build disconnected screens.

## Architecture decision proposal

Decision: one application, distinct modes, shared data contracts and shared protected notification services.

- Keep the existing production root as the only default public entry point.
- Refactor its hierarchy toward Signal Board first, with Coastal Atlas and Evidence Ledger as explicit destinations or expandable sections.
- Reuse the existing static GitHub Pages host, publication branch, data contracts, fallback, PWA manifest and guarded Worker/D1 boundary.
- Treat ui-prototype/ as a design fixture or candidate route only until it consumes the same current publication and passes the same artifact and browser gates.
- Do not maintain independent production data loading, alert text, freshness rules or source semantics in NG.
- Keep research-only geometry, experimental model products and unvalidated local impacts in a clearly marked research surface, not in the operational headline.
- Maintain one notification identity and one user preference model. Do not split users between app identities.

A replacement or separate application could become reasonable only if an independently accepted candidate demonstrates equivalent freshness and degradation, complete parity, no unsupported claim regressions, better blind scenario performance on identical fixtures, successful artifact/browser/accessibility/device gates, and a migration/rollback plan with one notification identity. No current evidence meets those conditions.

## Minimum useful release

The next release should be a Decision-First Signal Board, not a broad NG rewrite. It should provide:

1. one concise current headline with a source-health state;
2. one explicit what changed in the past 24 hours statement;
3. one next important 24-hour and one 72-hour window, with exact ET time;
4. separate observed, astronomical, official forecast/model and derived-assessment labels;
5. one clearly scoped Portland threshold status;
6. one local-context block for Camp Ellis/Ferry Beach that says when evidence is unavailable;
7. direct official alert links;
8. a compact evidence drawer linking source, retrieval/issue/valid time and limitations;
9. a visible path to Atlas, history and sources;
10. no stale duplicate NG route presented as current.

## Measurable acceptance

No usefulness score was invented in this review. Use the existing INTEL rubric on exact dated replay/live fixtures: current condition, drivers, material 24-hour change, key upcoming time, geographic applicability, practical monitoring or official action, and evidence/uncertainty.

Measure baseline before candidate on identical scenarios. Retain the existing target of at least 90% of applicable points overall, at least 80% per scenario, zero fabricated or unsupported safety/impact/skill claims, and median answer times of 10 seconds for headline/key window and 30 seconds for evidence/unknown. Report actual scores, sample counts and shortfalls. These are acceptance targets, not current results.

## Immediate priorities

1. Freeze NG as a non-operational design candidate and prevent stale public data from competing with production.
2. Correct the PROJECT_STATE code SHA mismatch before any engineering admission.
3. Run a read-only screen-to-question/source matrix against the current production app and exact replay fixtures.
4. Build the Signal Board hierarchy inside the existing production application, preserving all working modules.
5. Independently test current/stale/missing/conflicting data and derived event language.
6. Use the same candidate to expose Atlas and Ledger, rather than creating a second app.
7. Only then integrate further historical, local-evidence and notification capabilities that have passed their scientific and release gates.

## What not to build now

- A replacement NG app.
- A second public PWA or second notification identity.
- Offline coastal data or offline forecasts.
- Generic AI-generated storm narratives.
- A single composite hazard score that hides source roles.
- Road closure, property safety, flood depth or splashover claims without qualified evidence.
- More model families before existing forecast/input gaps are resolved.
- Automated camera depth/runup interpretation.
- A map filled with schematic or unsupported markers.
- Accuracy, probability or return-period claims without eligible validation pairs.

## Review limitations

This was a repository, live-product and public-source reassessment. It did not constitute physical iPhone acceptance, a new scientific acquisition, a full competitor usability study, a new forecast-skill analysis, or independent user research. The live inspection is a dated observation. Competitor capability descriptions are cited product claims unless identified as hands-on observation. Existing evidence remains authoritative for its original scope.

## Source and evidence index

- Production: https://nycguy.github.io/saco-coast-watch/
- NG route: https://nycguy.github.io/saco-coast-watch/ui-prototype/
- Main revision inspected: https://github.com/nycguy/saco-coast-watch/commit/d5a55a59ab7872b186f785ace5118bce7c876465
- Review checkpoint: https://github.com/nycguy/saco-coast-watch/commit/4b9551fe52e2a55b6a0fd4720eb3de6185a806fe
- NOAA Coastal Inundation Dashboard: https://www.tidesandcurrents.noaa.gov/inundationdb_info.html
- NOAA nowCOAST: https://oceanservice.noaa.gov/facts/nowcoast.html
- NWS Gray: https://www.weather.gov/gyx/
- MyCoast: https://mycoast.org/
- FloodMapp: https://www.floodmapp.com/
- Windy: https://www.windy.com/
- Surfline: https://www.surfline.com/
