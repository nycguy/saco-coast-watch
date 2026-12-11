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

## Evidence and tests

Focused Campaign III tests: 29 Python tests passed across historical, archive,
verification, wave and platform contracts. Platform JavaScript syntax
checks passed. The live artifact build passed and captured 240 CO-OPS observations
for each region plus NWS height/period guidance. NDBC 44007/44013 returned HTTP
403 in this environment and is shown as unavailable. Managed Chromium 1223
verified the artifact at 390px and 1440px; screenshots are retained under
`docs/campaign-3/evidence/`.
The reusable command is `tests/platform_smoke.py`.

The complete deterministic and artifact stages are now green: 281 Python tests,
256 Node tests, syntax, and SacoCast artifact verification. The local browser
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

Recurring cost remains $0. The artifact has no production target and no new
service, domain, Worker/D1, subscriber, or schedule. The protected acceptance
cohort remains intact. Campaign III continues with WP06 river/estuary context;
WP03 alternative wave paths remain blocked until an authoritative endpoint is
available.
