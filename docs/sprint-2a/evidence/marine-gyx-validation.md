# Marine source validation record

This record preserves the source gate used by Sprint 2A. It is an implementation
record, not an external certification.

## Accepted source

- Endpoint: `https://api.weather.gov/products/types/CWF/locations/GYX/latest`
- Product identity: NWS Gray (`KGYX`), `CWF` Coastal Waters Forecast.
- Retrieved: `2026-12-11T00:37:15.339678+00:00`.
- HTTP response: `200`, `application/ld+json`, `15,070` bytes.
- Observed CORS: `access-control-allow-origin: *`.
- Response SHA-256: `aed5a194f186c92dbe56407dc8ec5eedec606bed71aabe1448c67b16a2a0d0fd`.
- Accepted zone: `ANZ154`, “Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out 25 NM”.
- Zone metadata response SHA-256: `d415e438bbb7bb675cc9c0cbe5e176a865138ef9430b4ddb35a3dc1aad672c32`.

The full response body and metadata remain at the research checkpoint under
`docs/next-generation/evidence/sources/marine_gyx.*` and
`gyx_marine_zone.*`. The parser keeps the original zone text and native named
periods; it does not convert narrative wording into hourly or local surf values.

## Acceptance and failure behavior

Accepted fields are only those actually present in the official product:
issuance time, native period labels, wind, gust wording, seas, Wave Detail,
marine weather, visibility and the original text. The UI labels this as
regional marine guidance and keeps observed buoy conditions separate.

The connector rejects missing or future issuance, wrong product or office,
wrong/missing `ANZ154`, missing zone sections, empty products, malformed JSON,
HTML returned at HTTP 200, and profiles without a verified marine-zone
assignment. Products older than six hours are retained as `stale`, never
presented as current. A network/HTTP/source outage produces an explicit
unavailable state while core publication data remains renderable.

This source is free and public for this read-only browser use. No new paid API,
proxy, scheduler, notification path or production publication is introduced.
