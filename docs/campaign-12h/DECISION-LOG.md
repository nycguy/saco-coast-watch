# Campaign decision log

## 2026-12-11 — Initialization

- Started from the specified remote Sprint 2A baseline, not from local main.
- Preserved local source-aware coastal-intelligence work because it is not in
  the Sprint 2A ancestry.
- Created a cumulative branch and state files before further implementation.
- Chose integration of the local package as the first executable task because
  it is already implemented and validated, while avoiding duplicate S2A work.
- Retained the existing production acceptance restriction and no-deploy gate.

## Scientific decisions inherited

- Portland 12/13/14 ft MLLW thresholds do not transfer to Camp Ellis or beaches.
- RR9 is Camp Ellis point-specific total water and is not decomposed into tide,
  surge, setup or runup.
- NDBC observations are offshore; they are not breaking-wave measurements.
- NWS CWF is regional coastal-waters guidance, not a beach forecast.
- Missing data is unavailable, never zero risk or an all-clear.

## 2026-12-11 — WP1 Unified Coastal Outlook

- Added a display-only outlook over already captured source snapshots rather
  than adding a new production fetch or changing the delivery architecture.
- Kept Camp Ellis RR9, NDBC 44007 and regional York surf guidance in separate
  lanes with native UTC timestamps and explicit source roles.
- Represented gaps and missing regional timing as unavailable; no values are
  averaged and no composite risk score is produced.
- Preserved the classic timeline, chart/table/CSV routes, location/marine
  panels and existing production acceptance cohort.

## 2026-12-11 — WP2 Saco River Context

- Selected the canonical USGS OGC API v1 bounded snapshot contract after a
  read-only endpoint check; the legacy NWIS endpoint remains a failed research
  alternative, not a production dependency.
- Added an optional upstream Cornish display path with a hard 60-minute
  development freshness gate, bounded page/byte budgets, exact station/unit
  checks, duplicate/conflict handling and allowlisted next links.
- Preserved provisional/estimated qualifiers and station-gage stage datum;
  explicitly rejected estuary transfer, MLLW conversion, coastal flood depth,
  Camp Ellis prediction and unsupported NWPS sentinel forecasts.
- Kept source acquisition out of visitor code and did not change the
  independent publication, Worker, scheduler, Cloudflare, subscriber or
  operational accounting systems.

## 2026-12-11 — WP3 Historical Coastal Storm Library

- Embedded a compact, validated library in the existing durable
  `coastal-history.json` publication rather than adding a new delivery asset.
- Recovered four dossier records with fixed UTC windows and explicit evidence
  roles. Portland gauge comparisons require station and MLLW identity and are
  unavailable for dossiers without a matching observation.
- Added lazy dashboard rendering with a local search field. Existing recent
  event history, January 2024 reference, camera archive and fixed-window
  briefing behavior remain unchanged.
- Marked unretained source hashes and incomplete coverage explicitly; did not
  copy imagery, reconstruct forecasts or assign beach-specific impacts.

## Pending decisions

- Whether non-Ferry profiles remain in the first public launch set after physical
  device review.
- Whether future CWF ingestion belongs in the immutable server-side publication.
- Rights and retention for imagery.
- Owner release authorization after operational acceptance.

## 2026-12-11 — WP4 Forecast Archive Health

- Implemented a bounded validator for the recovered forecast-run contract;
  it records capture health only and deliberately publishes no accuracy or
  skill result.
- Required genuine issuance, explicit geographic/station identity, units,
  vertical datum, raw SHA-256, unique finite valid times and a valid horizon.
- Retained late and retrospective records for audit but excluded them from
  operational cohorts. Enforced duplicate detection, rolling retention labels
  and a byte budget without deleting history.
- Deferred collector and publication changes until a source-specific issue,
  station/datum equivalence and full-subset gate can be independently
  validated. This preserves the active production reliability cohort.

## 2026-12-11 — WP5 Bounded Wave Intelligence

- Validated the NWS GYX/70,49 coastal grid as a conditional source for native
  wave-height and wave-period interval display. The observed response did not
  provide directional, swell-partition or wind-wave fields, so those remain
  unavailable rather than derived.
- Added an optional reader and progressively disclosed UI panel that keeps
  grid guidance separate from NDBC offshore observations, NWS surf guidance
  and Camp Ellis RR9 total water.
- Kept Hampton and the nine Saco Bay / northern-open-coast locations as
  qualitative geographic explanations. No quantitative local wave, energy,
  runup, flood-depth or exposure score was introduced.
- Deferred WaveWatch/NOMADS, nearshore transformation and energy-flux work
  pending verified applicability, coverage, uncertainty and calibration.

## 2026-12-11 — WP6 Coastal Map Layer Contract

- Recovered MGS Beach Mapping ArcGIS and USGS 3DEP metadata evidence, while
  retaining failed MGS PDF retrievals as unavailable rather than treating them
  as evidence.
- Added a bounded GeoJSON validator with explicit roles, EPSG:4326 geometry,
  Southern Maine scope, rights status and feature/vertex/byte budgets.
- Rejected any property or label that implies flood depth, runup, breaking
  wave height or exposure scoring. Historical shoreline proxies remain dated
  geometry only; no overlay is activated until CRS, vertical reference, terms
  and lazy-load behavior are independently verified.

## 2026-12-11 — WP7 Notification, Camera and Preference Review

- Preserved the existing device-owned notification contract and its tested
  identity, origin, sound, retry, expiry, deduplication and delivery-history
  behavior.
- Made camera selection persistent on the local device, retaining Ferry Beach
  as the safe default and pausing the Ferry stream when Abellona is selected.
- Deferred server-side location/category selection and quiet hours because
  they require a separate schema, migration replay, IANA/DST policy, global
  budget and rollback review. No Worker, D1, subscriber or schedule change was
  made.

## 2026-12-11 — WP8 UI/UX Review

- Reviewed actual assembled 390px and 1440px coastal-intelligence renders and
  the six-width responsive/accessibility suite. Current Conditions remains
  first, disclosures remain progressive, unavailable states stay explicit and
  no horizontal overflow or evidence-backed cosmetic defect was found.
- Kept the owner-approved removal of the motion toggle. The operating-system
  reduced-motion preference remains the motion control, and physical iPhone
  Safari/VoiceOver remains a separate release check.

## 2026-12-11 — WP9 Challenge and Stretch Resource Guard

- The independent challenge passed the complete local suite, artifact checks,
  source-role guards and production restriction review. The candidate remains
  blocked from main/deploy by the active operational acceptance cohort and
  owner authorization gate.
- Added fail-closed mobile payload budgets for coastal intelligence (256 KiB),
  historical library (512 KiB) and briefing (1,000,000 bytes). These protect
  mobile latency and free-tier sustainability without deleting history or
  asserting scientific completeness.
