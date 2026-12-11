# Campaign III resource budget

The campaign remains development-only and targets $0 recurring cost. The WP02
historical capture used four event windows and four NOAA CO-OPS products per
window (16 bounded requests), capped each response at 2 MiB, and downsampled
source-native records to 30-minute display samples. Raw response SHA-256 values
are retained per product. The artifact has no visitor-side API fan-out: it
reads one immutable local bundle and stores only a product-scoped last-known-
good copy.

The corrected WP02/WP03/WP04/WP06/WP07/WP11/WP12/WP13/WP14/WP15/WP17
artifact contains twenty-three publication datasets (twenty-one JSON plus two
GeoJSON layers) and a 16-character publication identifier
(`2897a4eb68af1d5c`), totaling 1,750,822 dataset bytes. Two separate
4,457-byte regional issued-forecast
archives retain source-native GYX and BOX identities; their verification
artifacts remain zero-pair insufficient samples.
The 1,129-byte UNE dataset is a source-health record only: it contains no
observations. The separate 3,605-byte USGS Camp Ellis evidence dataset contains
ten bounded provisional observations and adds no visitor-side acquisition or
recurring service; its measurement datum is not mapped to MLLW.
The additional 2,682-byte USGS event-sample dataset contains ten approved
source-native records for each of the January 2024 and December 2022 windows;
it is not a complete archive and adds no recurring service.
The added Cape Cod historical cohort is source-native and
station-specific rather than a copy of the Portland library; the added tide
dataset is explicitly astronomical prediction, not observation or flood
forecast.
The added 398,721-byte NWS ANZ234 Feature is a bounded official marine-zone
geometry record and remains under the 2 MiB per-dataset cap.
The Portland historical library is 624,412 bytes and the Cape Cod library is
501,613 bytes: each of the eight events has
192 water levels, 96 hourly tide predictions, 192 departures and 192 pressure
records; wind is present for three events. NDBC/NCEI/NERACOOS and USGS probes
returned HTTP 403 and remain unavailable. No retry loop, paid service,
production branch, subscriber store, Worker/D1 write, or notification send was
used. The issued forecast archive is 5,175 bytes with one 16-point run; the
verification artifact is 712 bytes and has no compatible observations. The
geographic context is 7,969 bytes; the NWS zone response and MGS proxy are
bounded local layers with retained source hashes.
The 769-byte river-context status is a bounded source-health record with zero
observations after the USGS 403; it adds no recurring request or visitor fanout.
The 797-byte camera status is link-only metadata; no image retention, push
delivery, or recurring camera polling is introduced.

The independent review used bounded local inspection and added no runtime
dependency. Remaining measurements are hosted workflow duration, repository
artifact growth, and external-source quota headroom. Naming research used
bounded public API checks only and adds no runtime dependency. Passing a local
build does not establish whole-account sustainability.
