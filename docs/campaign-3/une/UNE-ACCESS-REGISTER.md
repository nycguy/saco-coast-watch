# UNE access, permissions and acquisition register

Status: research-only, no UNE bytes acquired.

## Bounded source probes

| Source | URL | Probe result | Interpretation |
|---|---|---|---|
| UNE monitoring portal | `https://data.iceandclimate.org/` | Managed HTTPS tunnel failed with `Tunnel connection failed: 403 Forbidden` | Environment restriction; not a provider response |
| UNE Box share | `https://une.app.box.com/s/6gm2pq078kwrdsxzy94zenltzu4gppmy` | Managed HTTPS tunnel failed with `Tunnel connection failed: 403 Forbidden` | Environment restriction; no authentication bypass attempted |
| USGS Camp Ellis page | `https://waterdata.usgs.gov/monitoring-location/432742070225401/` | Managed HTTPS tunnel failed with `Tunnel connection failed: 403 Forbidden` | Environment restriction; no station data acquired |

The same results occurred through the direct runtime HTTPS client, a bounded
escalated read-only probe, and the authorized browser surface. No TLS
verification was disabled, no authentication was attempted, and no repeated
retry loop was used.

`UNE-ACQUISITION-MANIFEST.json` is the durable acquisition record. It records
zero acquired files and does not reinterpret the owner-supplied inventory count
as observations.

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

