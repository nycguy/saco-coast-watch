# Campaign III resume instructions

Read `CAMPAIGN-STATE.json` first. Resume on
`implementation/coastal-platform-campaign-3`; do not branch from `main` and do
not reset the existing commits. The durable baseline is the Campaign II
verified HEAD `a36af1e2525da2c1089d32bb9549f03c06bd43cc`.

## Exact next task

WP02 is checkpointed in implementation commit
`101b8f24438068e8b67d607982b3e380c9ca1840`. WP03 implementation is checkpointed
in `96ddd2f2c39e32d855824886de6bb7e51ae9b1c4`. Run the complete local
validation, then continue WP03: probe NDBC, NCEI, and NERACOOS alternatives with bounded
HTTPS requests and integrate only source-identified directional/spectral/swell
records. Preserve native units, timestamps, station identity, and explicit
unavailable states. In parallel, advance the issued-forecast archive gate only
when source identity, geography, datum, units, issue time, valid time, and lead
time are compatible. Never call a weak sample accurate. The current archive
contains one new 16-point NWS GYX/70,49 run (issued 19:06:21Z), and its
verification status is `collecting` with zero compatible observation pairs.

WP04 is now checkpointed in `25ece3ac0770b2fa01cac313c752a3fb074a8c5b`. It
publishes the MGS historical shoreline subset, NWS ANZ154 polygon, coarse NOAA
station references, and ten beach comparisons. It deliberately leaves
structures, bathymetry and validated exposure unavailable.

Exact next task: advance WP06 using the existing USGS Cornish path. Capture only
station-identified level/discharge records, add hydrologic-lag context only when
time and geography are compatible, and preserve explicit HTTP 403/unavailable
states. Do not derive compound flood predictions.

The durable WP02 library is `data/historical-storms.json`: four Portland
8418150 event windows with observed water, hourly astronomical predictions,
departures, pressure, wind where available, and inherited source-linked impact
records. It is deliberately not a continuous archive. NDBC/NCEI/NERACOOS wave
paths and USGS historical river requests were HTTP 403 in this environment;
retain those gaps and continue with independent work.

After each coherent work package: run focused tests, run the full prescribed
suite before a release-sized checkpoint, commit implementation changes, update
Campaign III state/evidence in a second commit, and push only this development
branch when GitHub access is authorized. Never deploy, merge, touch subscribers,
modify Worker/D1, send notifications, or disturb the protected 72-hour cohort.

If a source returns 403, certificate failure, malformed content, or no data,
record it and continue with independent sources. Missing data is unavailable,
not zero hazard. At or after the next checkpoint, advance WP03 wave fixtures,
WP04 GIS, WP06 river context, WP07 preferences, WP08 accessibility, and WP09
competitive research until meaningful authorized work is exhausted or a genuine
platform limit blocks continuation.
