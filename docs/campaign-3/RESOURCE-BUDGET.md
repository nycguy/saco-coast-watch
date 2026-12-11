# Campaign III resource budget

The campaign remains development-only and targets $0 recurring cost. The WP02
historical capture used four event windows and four NOAA CO-OPS products per
window (16 bounded requests), capped each response at 2 MiB, and downsampled
source-native records to 30-minute display samples. Raw response SHA-256 values
are retained per product. The artifact has no visitor-side API fan-out: it
reads one immutable local bundle and stores only a product-scoped last-known-
good copy.

The WP02/WP03/WP04 artifact contains nine JSON datasets and a 16-character
publication identifier (`f3190ea87734b883`), totaling 722,473 dataset bytes.
Its historical library is 624,412 bytes: each of four events has
192 water levels, 96 hourly tide predictions, 192 departures and 192 pressure
records; wind is present for three events. NDBC/NCEI/NERACOOS and USGS probes
returned HTTP 403 and remain unavailable. No retry loop, paid service,
production branch, subscriber store, Worker/D1 write, or notification send was
used. The issued forecast archive is 5,175 bytes with one 16-point run; the
verification artifact is 712 bytes and has no compatible observations. The
geographic context is 7,969 bytes; the NWS zone response and MGS proxy are
bounded local layers with retained source hashes.

Remaining measurements are hosted workflow duration, repository artifact growth,
and external-source quota headroom. Passing a local build does not establish
whole-account sustainability.
