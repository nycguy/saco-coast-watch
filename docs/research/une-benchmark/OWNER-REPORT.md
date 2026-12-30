# UNE-002 independent benchmark and roadmap

Scope revision 3 · owner-authorized manual admission · candidate branch `implementation/une-benchmark`

## Verdict

**Execution result: GO for the bounded, evidence-based assessment and roadmap.**

**Product result: conditional GO for future planning; HOLD on direct UNE integration, copied assets, public-data reuse, scientific superiority claims, alerts, and production changes.**

The assessment is complete to the evidence that was eligible in this session. Public repository source inspection and registered SacoCast evidence support a useful technical/product benchmark. Live UNE pages, the requested storm explorer, and current upstream service responses were not reachable through the available no-cost browser/network surfaces. Those gaps are recorded as blocked or deferred, not converted into assumptions. A fresh independent reviewer must assess the exact candidate commit; this implementer does not self-accept.

## What UNE appears to provide

The immutable public source snapshot describes a broad research-facing network: wave buoys, water-quality buoys, a radar, weather, marsh and pond stations, a seismometer and Camp Ellis jetty gauges. Its README describes hourly static publication, station pages with latest values and charts, CSV/XLSX downloads, raw data, a public-friendly explanation layer, comparative long-record analyses, and source families spanning Sofar, Coastal Measures/CUMULUS, UNE ArcGIS, NOAA and USGS. The pinned source manifest lists 15 instrument/station entries; the count is a source-code observation, not a live availability claim.

This is a strong breadth benchmark, not a production or scientific-validation verdict. The same README says the readings are automatically processed rather than a reviewed scientific dataset, flags optical-sensor drift and non-calibrated tryptophan, and warns that wind on wave pages is estimated. The architecture therefore demonstrates useful presentation and source aggregation while leaving source-specific rights, datum, deployment, QC and validation as separate gates.

## Competitive gap scorecard

| Capability | UNE evidence | SacoCast position | Recommendation | Limitation |
|---|---|---|---|---|
| Station breadth | 15 entries in public source manifest | Existing project has richer registered science/operational safeguards but no permission to depend on UNE | Use a source registry and link-out strategy; do not clone UNE | Static source evidence, not live availability |
| Current station exploration | Static station pages, latest JSON/CSV pattern and map code | SacoCast should answer current local conditions first | Add provenance, freshness and graceful failure around existing architecture | No rendered live UX check |
| Research explanation | “Saco Bay, explained” and long-record analysis described | Existing SacoCast research packages already cover many science gates | Link to approved research evidence and expose limits, not a parallel analysis platform | No new numerical qualification |
| Downloads/data access | README describes downloads and UNE Box archive | SacoCast can prefer documented official upstreams and immutable evidence | Treat public visibility separately from reuse rights | Terms and licenses not established |
| Forecast/alerts | UNE storm/explore/forecast route was not live-verified | SacoCast forecast work has zero eligible pairs in registered evidence | Implement contracts and evaluation fixtures before claims or alerts | No current UNE forecast observation |
| Visual context | maps, radar, cameras/media and geospatial features are named or source-described | SacoCast can link evidence-backed context | Require asset rights, datum/vertical control and uncertainty | No live image/device inspection |
| Mobile decision support | not live-verified | highest product opportunity for SacoCast | optimize for current, change, next window and official warnings in seconds | baselines must be measured later |
| Scientific transparency | README has useful caveats but live metadata contract not verified | SacoCast can lead with source identity, QC, issue/valid and rights | make provenance and “unknown” first-class | no claim of superiority yet |

## Priority differentiators

1. **Trustworthy local answer in seconds:** current station state, 24-hour change, next 24/72-hour critical windows and a visible “why this is known” trail.
2. **Evidence before synthesis:** every value carries source, station/deployment, units, QC, datum/sensor-zero, issue/valid time, freshness and rights state. Unknown or ineligible remains unknown.
3. **Decision-safe storm recaps:** compare equivalent, predeclared metrics; retain forecast revisions and alert updates; never add wave height to still water, turn Portland thresholds into local thresholds, or infer property/road impact.
4. **Resilient, permission-aware aggregation:** official upstream adapters first; UNE link-out or authorized feeds only; stale-cache and source-health states are visible.
5. **Mobile and accessible context:** readable at device width, low-bandwidth fallback, clear attribution, no dependence on copied UNE UI/assets.

## Architecture decision

**Enhance the existing SacoCast architecture; do not make UNE a production dependency and do not create a parallel intelligence platform.** Add a source registry/data-contract layer in a separately authorized implementation scope, reusing INTEL-001–032 and existing engineering safeguards. Each adapter should declare source identity, deployment, variable, units, coordinate/datum, QC, issue/valid time, cadence, delay, license/attribution, rate limit, CORS/auth, retention and fallback. Cache only permitted data; preserve provenance and hashes; distinguish UTC storage from Eastern display time; use bounded retries and stale/error states.

Preferred integration order:

- official NOAA/NWS/USGS/NERACOOS services after current terms and contract checks;
- SacoCast-owned or explicitly authorized feeds;
- UNE deep links where stable and permitted;
- UNE data or visual assets only after written rights and scientific validation;
- no integration when identity, rights, datum, QC or cost cannot be verified.

## No-go items for this assignment

- no production, workflow, Worker/D1, schedule, subscriber, notification, app or dependency change;
- no UNE Box/archive acquisition, re-publication, derivative, or private identifier;
- no copying UNE source code, UI, artwork, maps or media;
- no paid API, provider fallback, new account or additional execution spend;
- no forecast skill, flood probability, closure, routing, property impact or “superior to UNE” scientific claim;
- no wave-plus-water-level arithmetic and no transfer of Portland MLLW thresholds to Camp Ellis or a local marsh;
- no alert test notification or acceptance-cohort operation;
- no blanket crawl, guessed routes, repeated failed requests or bypass of access controls.

## Bounded discovery coverage

The evidence ledger records the discovery path and disposition for the landing/navigation, station/archive/download, Dec 28–29, Dec 24, peak CSV, Explore/Compare/forecast/map, radar/camera/geospatial, about/site-use/attribution/contact, Maine Mesonet and WebCOOS sections. Live pages and partner routes that could not be reached are explicitly blocked or candidate-not-probed. No route was guessed and no download was acquired. Maine Mesonet and WebCOOS are inventory-only candidates pending a working permitted probe and terms review.

## Genuine blockers requiring owner intervention

These are real blockers for a future integration or live-verification rerun, not blockers to documenting the bounded assessment. The actual-model item remains an admission/review blocker for final acceptance:

- provide a working permitted browser/network surface if live UNE UI, storm explorer, camera, radar and device-sized verification are required;
- establish the license/terms and reuse permission for UNE public downloads, Box, CUMULUS, ArcGIS, Sofar, media and geospatial assets;
- identify station/deployment, datum/sensor-zero, QC and retention contracts for any source selected for automation;
- authorize a separate science/engineering scope for forecast cohorts, marsh/geospatial validation, alerting or production changes;
- provide an independent GPT-6.2 result reviewer against the immutable candidate commit.
- confirm the actual model used for this attempt and whether it was included-only before task writes; the manual record currently says the provider label is unavailable and does not fabricate that fact.

## Acceptance status

The candidate includes the bounded evidence ledger, source inventory, non-overlap matrix, storm-case limitations, roadmap traceability, deterministic validator and recovery note. The validator is intended to fail unsafe synthetic cases for missing metadata, ambiguous rights, malformed records, permission-gated eligibility, displaced-buoy QC and duplicate/late alerts. The allowed-path check is performed against the assignment baseline. The remaining status is **independent result review pending**.
