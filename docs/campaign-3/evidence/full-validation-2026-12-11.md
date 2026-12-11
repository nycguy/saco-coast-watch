# Campaign III validation evidence — 2026-12-11

## Deterministic and artifact stages

- `python3 -m unittest discover -s tests -q`: **310 tests passed** after adding
  the source-preserving UNE ingestion, USGS Camp Ellis contract, and shared UNE
  publication-boundary tests. The prescribed pinned-browser stage remains
  unavailable at its missing executable path.
- `node --test tests/*.mjs alerts/test/*.test.mjs`: 261 tests passed.
- JavaScript syntax checks passed for the existing SacoCast, EastCast, alert,
  and service-worker files.
- `scripts/build_validation_artifact.py dist` and
  `scripts/verify_site_artifact.py dist` passed. The generated feed data in
  `dist` is explicitly test-only and does not replace production data.

## WP02 follow-up validation

After the historical storm library was added, the deterministic rerun recorded
`python3 -m unittest discover -s tests -q`: **287 tests passed**. The Node suite
recorded **261 passed**, all JavaScript syntax checks passed, and both validation
artifact commands passed again. The Campaign III focused suite recorded **33
tests passed** across 28 Python historical/archive/GIS/river/platform tests and
5 Node control tests, including event selection, source isolation, camera
freshness, quiet hours and resource budgets.

## Browser stages

Using the explicitly configured workspace Chromium executable
`/workspace/.sacocast-tools/browsers/chromium-1223/chrome-linux64/chrome`
(reported browser version `148.0.7778.96`):

- Tide/OFS briefing: passed desktop/mobile.
- Responsive/accessibility: passed 320, 375, 390, 430, 768, and 1440px.
- Weather alert responsive: passed 1440, 390, and 375px.
- Camp Ellis total-water: passed desktop/mobile.
- Coastal intelligence: passed desktop/mobile.
- Push UI: passed.
- Location/marine: passed six widths and outage/stale isolation.
- Map smoke: blocked by the managed environment; Leaflet initialized with
  18 requested tiles but zero loaded and the rendered blank fraction was
  `0.9871`. No TLS check was disabled and no external browser pass is claimed.
- EastCast smoke: blocked at Leaflet map initialization in the same external
  tile environment. Its deterministic/unit coverage remains passed.

## Campaign III artifact browser check

The independently assembled platform artifact passed a local browser check at
390px and 1440px. The page reported `Verified publication`, displayed current
Portland water level, switched to `New Hampshire Seacoast` and the `Seavey
Island` station, and displayed `2 independently failed source dataset(s)` for
the two NDBC HTTP 403 results. No failed NDBC source was rendered as zero. The
refreshed 390px evidence selected the January 2018 historical event, showed
`Portland gauge 8418150`, rendered the historical chart, and displayed the
source-linked documented impact section. The archive includes four real NOAA
CO-OPS event windows; wave and river roles remain unavailable rather than
inferred.

The subsequent WP03 browser refresh also displayed the retained one-run issued
forecast archive, `insufficient_sample` verification status, and the linear
source-native wave energy-density status. No accuracy result was displayed.
The WP04 refresh additionally displayed `10 beaches` and `4 historical
shoreline features`; no exposure score, structure layer or bathymetric claim
was shown.
The WP06 refresh displayed River Conditions as `Unavailable` with the USGS
HTTP 403 source reason and no zero-valued observations. The WP07 refresh
displayed local alert-category, quiet-hour, sound and camera freshness controls
plus the bounded resource status. Both camera entries were shown as
captured-frame unavailable; no notification was sent.
The corrected platform refresh published 14 datasets (`5956b894910aed49`), including SHA-256-covered
MGS shoreline and NWS ANZ154 GeoJSON layers rendered in an inline map. The
New Hampshire selector correctly suppresses Saco Bay-only GYX wave guidance.
Historical storms render observed water, astronomical tide, departure, pressure
and wind series with a screen-reader table for the visible cohort. The LKG
failure path now revalidates every cached dataset before recovery and rejects
partial or legacy caches.
The Cape Cod selector displays the real Woods Hole gauge, while Saco Bay-only
GIS, storm and river context is unavailable for Cape Cod and no NDBC 44020
wave value is substituted.
The Cape Cod wave panel separately displays the source-native NWS BOX/91,66
height/period/component lanes; it does not reuse the Saco GYX grid or claim a
beach breaking-wave result.
The WP08 platform browser check covered all six requested widths, focused the
Water-level alerts checkbox by keyboard, and injected a 503 camera dataset
failure. The publication remained usable and only camera freshness degraded.
The WP06 refresh displayed River Conditions as `Unavailable` with the USGS
HTTP 403 source reason and no zero-valued observations.

WP13 refresh: the artifact contains 17 datasets with publication
`8792bd9e41396da0` and 1,337,228 dataset bytes. A separate Cape Cod historical
library contains four Woods Hole 8447930 event windows with observed water,
hourly astronomical predictions, departures, pressure and wind where available.
A separate 12-record CO-OPS Woods Hole high/low prediction dataset is rendered
as astronomical prediction only. The platform smoke passed with Cape Cod
selected, showing the Woods Hole gauge, next astronomical tide, four-event
historical status and source-native regional wave guidance. No Portland
thresholds, Saco Bay GIS, Cornish river records or unrelated wave station values
were transferred.

WP14 refresh: the official NWS ANZ234 Buzzards Bay Feature was captured at
398,721 bytes and passed polygon identity checks. The immutable publication
contains 18 datasets (`82e1a66846194ecb`, 1,735,948 dataset bytes). Cape Cod
alone renders the geometry as `1 marine zone`; the platform does not present it
as shoreline exposure, inundation, bathymetry or beach-wave transformation.
The focused platform and independent-review tests passed, and the six-width
platform smoke remained green.

WP16 refresh: `data/forecast-archive-cape-cod.json` retains one real NWS
BOX/91,66 issued wave-height run with 22 source-native points and explicit
product/geographic identity. The GYX and BOX verification artifacts both have
zero compatible observation pairs and display `insufficient_sample`. No
accuracy, skill, beach impact or cross-region matching is claimed.

WP17 UNE refresh: the portal and Box share failed at the managed HTTPS tunnel
with `Tunnel connection failed: 403 Forbidden` in direct, escalated and browser
probes. No UNE files or permissions were acquired. The USGS Camp Ellis page and
documented OGC API were separately reachable through the approved public
web-fetch path.
The synthetic UNE ingestion contract suite passed five tests covering DST
offset preservation, UTC normalization, QC qualification, duplicate conflicts,
missing flags and byte limits. The platform artifact now contains 23 datasets;
its UNE record is explicitly access-blocked with zero UNE observations.

WP18 USGS partner capture: the USGS page supplied the Camp Ellis station name,
estuary type, coordinates `43.46162777777778,-70.3817`, continuous start
2016-04-21, daily start 2016-04-22, field-measurement start 2024-02-14,
Eastern/DST handling and NAVD88 site-altitude datum. The OGC continuous-values
endpoint supplied ten actual six-minute observations for parameter 00065,
statistic 00011, unit ft, from 00:00 through 00:54 UTC on 2026-12-11. All ten
were Provisional, so zero were classified approved/qualified. The normalized
sample is in `data/usgs-camp-ellis.json`, shown in the platform as a bounded
source-native local-gage card, and is not converted to MLLW or assigned a flood
threshold.

The same OGC API returned ten `Approved` source-native records in each bounded
January 10–14, 2024 and December 20–25, 2022 query. The first ten six-minute
records were retained in `data/usgs-camp-ellis-event-samples.json` and are
shown when the matching inherited event is selected. They are explicitly not a
complete event archive, not a Portland-compatible MLLW series, and not a
forecast-verification cohort.

WP18 UNE continuation: `scripts/une_usgs.py` now provides a source-native,
fail-closed NWIS contract for site `432742070225401`, preserving variable codes,
units, qualifiers, offset-to-UTC timestamps and source metadata when a permitted
payload is supplied. `scripts/une_publication.py` provides the shared candidate
publication boundary: one bounded dataset per station, explicit product-local
namespace, source-health isolation, SHA-256 manifest verification and a
whole-bundle tamper check. Its focused UNE suite now has 18 contract tests (7
ingestion, 3 USGS, 5 publication and 3 manifest tests). The USGS evidence is a
bounded normalized sample; no raw connector response was retained, and no UNE
bytes or permissions were acquired.

The sidecar scientific/engineering review then identified and the implementation
corrected invalid-numeric qualification, malformed-row handling, missing USGS
variable/unit identity, publication-ID recomputation, raw-hash validation,
duplicate station overwrites, path-safe station identifiers and total-publication
resource bounds. The focused UNE suite passed again after these corrections.

The independent platform browser smoke was rerun with system Chromium after
the UNE work: 320/375/390/430/768/1440 responsive paths, publication integrity,
last-known-good recovery, regional gates, source isolation and the visible
UNE access-blocked status passed. No external map-tile pass is claimed.
