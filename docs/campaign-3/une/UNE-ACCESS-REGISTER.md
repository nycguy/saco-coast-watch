# UNE access, permissions and acquisition register

Status: research-only for UNE files; no UNE Box or portal observation files acquired.
USGS Camp Ellis partner metadata and a bounded 10-observation OGC sample were
acquired through an approved public web-fetch path and are kept separate from
the access-blocked UNE publication.

## Bounded source probes

| Source | URL | Probe result | Interpretation |
|---|---|---|---|
| UNE monitoring portal | `https://data.iceandclimate.org/` | Managed HTTPS tunnel failed with `Tunnel connection failed: 403 Forbidden` | Environment restriction; not a provider response |
| UNE Box share | `https://une.app.box.com/s/6gm2pq078kwrdsxzy94zenltzu4gppmy` | Managed HTTPS tunnel failed with `Tunnel connection failed: 403 Forbidden` | Environment restriction; no authentication bypass attempted |
| USGS Camp Ellis page | `https://waterdata.usgs.gov/monitoring-location/432742070225401/` | Managed runtime tunnel failed with `Tunnel connection failed: 403 Forbidden`; public web fetch returned station metadata | Metadata acquired through alternate authorized public path; runtime tunnel result is not provider unavailability |

## Acquired USGS partner evidence

The documented USGS OGC API endpoint
`https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items` returned
a bounded 10-feature GeoJSON sample for `USGS-432742070225401`, parameter
`00065`, statistic `00011`, unit `ft`, with six-minute timestamps from
`2026-12-11T00:00:00Z` through `00:54:00Z`. All ten values were marked
`Provisional`; they are retained as source-native observations but none are
classified as approved/qualified. Coordinates, station name, estuary type,
continuous/daily coverage dates, Eastern/DST behavior and NAVD88 site-altitude
datum were retrieved from the USGS page. The measurement datum was not mapped
to MLLW, and no Camp Ellis threshold was inferred.

Durable evidence is `data/usgs-camp-ellis.json` and the parser contract is
`scripts/une_usgs.py`. The normalized evidence has `raw_sha256: null` because
the connector returned extracted JSON rather than a retained raw response body;
the immutable platform publication still hashes the normalized dataset.

The same UNE results occurred through the direct runtime HTTPS client, a
bounded escalated read-only probe, and the authorized browser surface. No TLS
verification was disabled, no authentication was attempted, and no repeated
retry loop was used. The USGS OGC request was a separate bounded public-web
retrieval, not a bypass of the managed runtime tunnel.

`UNE-ACQUISITION-MANIFEST.json` is the durable acquisition record. It records
zero acquired UNE files; the separate bounded USGS partner evidence is counted
explicitly and is not used to reinterpret the owner-supplied UNE inventory count
as observations.

The portal-linked official Box variants `https://une.box.com/s/...` and
`https://app.box.com/s/...` were also checked through the public web-fetch path;
both returned `empty_content`. No authentication, undocumented download URL,
or access-control bypass was attempted, and no Box file was acquired.

## Permissions status

UNE attribution is required. The program contact documented by the supplied
inventory is Dr. Will Kochtitzky (`wkochtitzky@une.edu`). Data licensing,
automated-access permission, rate limits, raw-data redistribution, derived-data
redistribution, and commercial/noncommercial terms are all `not_verified`.
The public Box URL is not treated as permission to republish files.

## Draft owner inquiry

> Subject: UNE monitoring data access and derived-data permission for Campaign III
>
> We are evaluating a development-only, zero-cost coastal monitoring integration
> for SacoCast and an independent Coastal Intelligence Platform. Could you
> confirm the supported automated access method, request limits, attribution
> language, license, and whether raw UNE files may be retained in private
> research storage or redistributed? We would preserve station identity, native
> units, quality flags, corrections and provenance, and would not publish raw
> files or operational alerts without permission. Please also identify the
> authoritative metadata for Spotter_RamIsland, Spotter_BiddefordPool,
> Ram_Island, Marsh, Radar_RamIsland and the BlueSonde stations, including
> coordinates, variables, units, sampling interval, datum and known bad periods.

This is a draft only. It has not been sent.

