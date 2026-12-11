# Campaign III resource budget

The campaign remains development-only and targets $0 recurring cost. The new
builder makes at most three bounded HTTPS requests per region/build: one
CO-OPS request per region, one NDBC request per region, and one NWS grid
request. Each response is capped at 2 MiB and the local publication manifest
records every dataset hash. The artifact has no visitor-side API fan-out: it
reads one immutable local bundle and stores only a product-scoped last-known-
good copy.

The first live build produced five JSON datasets and a 16-character publication
identifier. CO-OPS returned 240 observations for each station; NWS returned
native height/period lanes; NDBC returned HTTP 403 and was retained as
unavailable. No retry loop, paid service, production branch, subscriber store,
Worker/D1 write, or notification send was used.

Remaining measurements are hosted workflow duration, repository artifact growth,
and external-source quota headroom. Passing a local build does not establish
whole-account sustainability.
