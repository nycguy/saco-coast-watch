# Campaign III owner report — initial implementation checkpoint

## Outcome

Campaign III began from `a36af1e2525da2c1089d32bb9549f03c06bd43cc`, the verified
HEAD of `implementation/sacocast-12h-campaign-2`, and created the isolated branch
`implementation/coastal-platform-campaign-3`. The first work package is
implemented through commits `47c7bb9c05929c7f1b8a32069d71b32767846671` and
`101b8f24438068e8b67d607982b3e380c9ca1840`; no production deployment or
notification was performed.

## Actual functionality

- `platform/` is a distinct PWA artifact with a separate manifest, icon,
  service-worker application identity, cache/storage namespace, and notification
  preference namespace.
- `scripts/build_platform_artifact.py` captures bounded NOAA CO-OPS observations
  for Portland 8418150 and Seavey Island 8419870, NWS GYX/70,49 native wave
  guidance, and NDBC wave/swell fields when available.
- `data/regions/v1.json` keeps Saco Bay and New Hampshire Seacoast station
  identity, datum, geography, and limitations separate.
- `data/publication-manifest.json` uses SHA-256 per-dataset integrity and the
  browser retains only a product-scoped last-known-good bundle. Dataset failures
  are isolated and visible.
- The platform UI puts current conditions first, renders native wave lanes,
  offers a second-region selector, and stores quiet hours, notification, and
  camera-freshness preferences locally under the new namespace.
- The selected region now renders the bounded 240-observation NOAA CO-OPS
  history series as an accessible bar history view; no unavailable wave, wind,
  pressure, river, or beach history is inferred from it.
- The platform now renders a four-event historical storm library for Portland
  8418150. Each event includes 192 observed water levels, 96 hourly
  astronomical predictions, 192 nearest-hour departures, and 192 pressure
  records; three events include 192 wind records. Source-linked documented
  impacts are displayed separately from measurements.
- Historical capture retains per-product URLs and SHA-256 hashes and records
  NDBC/NCEI/NERACOOS wave and USGS river gaps as unavailable. No forecast
  accuracy result is claimed.
- A legitimate NWS GYX/70,49 revision issued at `2026-12-11T19:06:21Z` is
  retained in `data/forecast-archive.json` with 16 native intervals and raw
  SHA-256 integrity. The platform reports one retained run and
  `insufficient_sample` verification with zero compatible observations.
- Wave guidance now exposes five linear bulk energy-density intervals derived
  from source-native Hs using `rho*g*Hs²/16`; this is explicitly not beach
  energy flux, transformation, runup, or impact severity.
- The independent platform now publishes a 7,969-byte geographic context
  dataset: four MGS historical shoreline features, one real NWS ANZ154 marine
  zone polygon, coarse Portland/Seavey station references, and ten named beach
  comparisons. The location-intelligence panel exposes qualitative context only;
  structures, bathymetry and validated wave exposure remain unavailable.
- The platform includes a station-identified USGS Cornish river source-health
  record and River Conditions panel. The bounded request returned HTTP 403, so
  zero river observations are published and no lag-aware or compound result is
  inferred.
- Local controls now normalize alert categories, quiet hours, sound preference,
  duplicate suppression, camera freshness and publication resource budgets.
  Two official camera links remain link-only with no captured frames. This is
  not operational notification delivery and no subscriber or Worker/D1 state
  was accessed.
- The publication now caches only complete verified bundles and revalidates
  every cached dataset before whole-publication recovery. Forecast verification
  requires forecast and observation source/station identity in addition to
  geography, units and datum.
- The geographic context is now a rendered inline map using two immutable
  GeoJSON datasets; GYX wave guidance is explicitly gated to Saco Bay, and the
  New Hampshire view does not display it as locally applicable. Historical
  event charts include tide, departure, pressure, wind and gust series plus an
  accessible data table.
- Bounded naming research ranks CoastSignal, CoastAtlas, ShoreCurrent, ShoreLens
  and CoastBeacon. CoastIQ and ShoreCast are excluded; no rename or domain
  purchase was made. The GitHub collision checks are not trademark clearance.
- The independent WP10 challenge review passed fifteen repository checks covering
  immutable publication integrity, production boundaries, TLS posture,
  accessibility semantics, scientific role separation, failure isolation and
  release restrictions. Its explicit limitations remain in
  `evidence/independent-review.json`.
- A bounded third-region demonstration now acquires real NOAA CO-OPS Woods Hole
  observations (station 8447930) for Cape Cod. NDBC 44020 returned HTTP 403,
  and Cape Cod correctly receives no Saco Bay GIS, Portland storm, or Cornish
  river context. No threshold or wave value was transferred.
- Cape Cod now also consumes an independent NWS BOX/91,66 coastal-grid
  publication with native height, period, secondary period and wind-wave lanes.
  It is source-native model guidance, not buoy observation or beach
  transformation, and remains isolated from the GYX/Saco publication.
- Cape Cod now has a separate four-event Woods Hole 8447930 historical storm
  cohort with observed water, astronomical tide, departures, pressure and wind
  where available. Twelve NOAA CO-OPS high/low predictions are published as a
  separately identified astronomical-prediction dataset; no Portland threshold
  or Saco Bay historical record is transferred.
- Cape Cod also renders the official NWS ANZ234 Buzzards Bay marine-zone
  Feature as a 398,721-byte immutable geometry dataset. It is labeled as
  marine-zone context only and does not claim shoreline exposure, inundation or
  beach transformation.
- The forecast capture tool now accepts explicit product and geographic
  identities. A real BOX/91,66 issued wave-height run is retained separately
  from GYX/70,49 with 22 native points; both regional verification artifacts
  report zero compatible observations and `insufficient_sample`, not accuracy.
- The UNE workstream now has a source inventory covering the reported 3,082
  daily CSV files and P0 stations, a station-registry and permissions contract,
  and a draft inquiry that has not been sent. UNE portal/Box runtime, escalated
  runtime and browser probes failed at the managed tunnel with 403 before
  provider responses. A separate approved public fetch acquired USGS Camp Ellis
  station metadata and a bounded 10-observation OGC sample; no UNE files were
  acquired.
- `scripts/une_ingest.py` is implemented and tested against synthetic fixtures:
  offset-bearing timestamps are normalized to UTC while original offsets and
  raw values remain, QC flags qualify only flag 1, conflicts and malformed
  rows are rejected, and bounded SHA-256 provenance is retained. The platform
  publishes UNE only as an access-blocked research candidate with zero
  observations.
- `data/usgs-camp-ellis.json` now retains the actual source-native USGS sample:
  parameter 00065, statistic 00011, feet, ten six-minute provisional values,
  coordinates, site type, operating history and NAVD88 site-altitude datum.
  The sample is displayed as a bounded local gage card, explicitly not MLLW;
  no Camp Ellis threshold or tide departure is derived.
## Evidence and tests

Focused Campaign III tests: 53 tests passed across 48 Python historical,
archive, verification, wave, GIS, river and platform contracts plus 5 Node
control tests. Platform JavaScript syntax
checks passed. The live artifact build passed and captured 240 CO-OPS observations
for each region plus NWS height/period guidance. NDBC 44007/44013 returned HTTP
403 in this environment and is shown as unavailable. Managed Chromium 1223
verified the artifact at 320, 375, 390, 430, 768 and 1440px, including keyboard
focus and camera failure isolation; screenshots are retained under
`docs/campaign-3/evidence/`.
The reusable command is `tests/platform_smoke.py`.

The complete deterministic and artifact stages are now green: 309 Python tests,
261 Node tests, syntax, and SacoCast artifact verification. The local browser
stage passed tide/briefing, responsive/accessibility, alerts, Camp Ellis,
coastal intelligence, push, and location/marine suites. Map and EastCast remain
blocked only at external tile loading in the managed environment; no TLS bypass
or external browser pass is claimed. Full details are in
`evidence/full-validation-2026-12-11.md`.

## Scientific limitations

No forecast accuracy, beach-specific wave height, runup, setup, inundation,
exposure, or compound-flood prediction is claimed. Portland thresholds remain
limited to Portland. Seavey Island is an estuary reference, not a beach gauge.
NWS wave fields remain model guidance; NDBC failure is not replaced with another
station or fabricated value.

## Resource and release status

Recurring cost remains $0. The corrected platform publication contains 22
SHA-256-covered datasets (`841cb5d71ac16ba5`). The artifact has no production target and no new
service, domain, Worker/D1, subscriber, or schedule. The protected acceptance
cohort remains intact. Campaign III continues with WP08 integrated validation
and WP09 naming research complete; WP10 independent review has passed its local
challenge checks. The safe hosted workflow is blocked because GitHub does not
install the branch-only workflow on `main`; enabling it would require an
unauthorized main-branch change. Release-readiness remains development-only;
WP03 wave alternatives and WP06 river observations remain blocked until
authoritative endpoints are available.
