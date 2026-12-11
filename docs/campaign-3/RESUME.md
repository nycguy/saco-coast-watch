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

WP06 is now checkpointed in `4bd1ef327e145786a704b164a38aef766653233c`. The
USGS Cornish request returned HTTP 403 in the managed environment, so the
platform exposes an explicit station-identified unavailable state and no
discharge, stage, lag, or compound result.

Exact next task: advance WP07 with deterministic contracts for product-local
notification preferences, quiet hours, alert categories, duplicate suppression,
camera freshness and bounded resource controls. Keep all state under the
Coastal Intelligence Platform namespace; do not access subscribers, send live
notifications, or modify Worker/D1.

WP07 is now checkpointed in `01544c5579005d0a34be2909f29b7e20cf48c7ea`. The
controls are local development behavior, not operational notification delivery:
the camera dataset contains two official links with no captured frames, and
resource status is calculated from the immutable publication manifest.

WP08 is now checkpointed in `9f0dc600693b35cf0bd8002f5d090f0cef61d951`.
The platform smoke covers 320, 375, 390, 430, 768 and 1440 pixels, keyboard
focus for alert controls, and camera-source failure isolation.

WP09 is checkpointed in `5893e6ed4311f12e10329e7a32846e54f5dfc115`. The ranked
shortlist is in `NAMING-SHORTLIST.md` and the public checks are in
`evidence/naming-research.json`; CoastIQ and ShoreCast are excluded and the
application was not renamed.

WP10 local challenge review initially identified LKG recovery, forecast identity,
GIS visualization, regional wave applicability, historical-series accessibility,
maturity and register defects. The corrected implementation is checkpointed in
`3ee998690b412ee98ce2a15eb64780802b87df5d`; the review now records 11 passed
checks. The platform publication has 13 SHA-256-covered datasets, including
two rendered GeoJSON layers, and the New Hampshire selector suppresses Saco
Bay-only GYX wave guidance.

The safe `forecast-archive-validation.yml` workflow was inspected and a
dispatch was attempted. GitHub returned HTTP 404 because the workflow is not
installed on `main`; enabling it would require an unauthorized main-branch
change. Do not alter main to unblock it. Local validation remains authoritative
for this checkpoint, with the external map/EastCast tile limitation preserved.

WP11 is checkpointed in `26b45c299f9101faf2cefa42e4a790637f34a22b`. Cape Cod
uses the real NOAA CO-OPS Woods Hole station 8447930 and currently has no
authoritative NDBC 44020 wave result, no Cape Cod GIS layer, no compatible
historical storm cohort and no river context. The platform gates those gaps
instead of showing Saco Bay data.

WP12 is checkpointed in `c548f3c788afd8cece942109f76b35f329fcf158`. Cape Cod
also has a separate immutable NWS BOX/91,66 guidance dataset with native wave
height, period, secondary period and wind-wave lanes. These are model-grid
fields, not buoy observations or beach transformation.

WP13 is checkpointed in `1e355aea6799a48d3c666072852ec3dd2a1b97e5`. Cape Cod
now has a separate four-event Woods Hole 8447930 historical cohort with
observed water, astronomical predictions, departures, pressure and wind where
available, plus the separate 12-record NOAA CO-OPS astronomical tide dataset.
The UI uses the Cape library only for Cape Cod, retains station identity and
datum, and does not transfer Portland thresholds or Saco Bay context.

Exact next task: execute WP14 stretch coastal context. Probe bounded official
Cape Cod marine-zone geometry, integrate it only if source identity, region
applicability, display semantics and the mobile artifact budget remain clear,
then run focused tests, update the registers, commit and push. If the source
is unavailable or semantically unsuitable, record that exact gap and continue
with shared publication, failure isolation, accessibility and reliability
backlog; do not stop at this checkpoint.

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
