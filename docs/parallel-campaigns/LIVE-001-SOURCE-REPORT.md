# LIVE-001 source qualification and adapter handoff

Status: expanded implementation and evidence complete for the assigned development branch; production integration and deployment intentionally not performed.

Branch: `research/coastal-operational-sources`

Baseline: `4175725806493806644e5b38c4150eb18bbc7f89`

## Current source evidence

The read-only qualification run was captured at `2026-12-12T13:20:37Z` in
[`live-001-source-evidence.json`](evidence/live-001-source-evidence.json).
It contains normalized summaries and representative records, not an unrestricted
raw-response archive.

| Source | Actual result | Role and applicability | Quality/freshness boundary |
|---|---|---|---|
| NOAA CO-OPS station `8418150` | HTTP 200; 133 six-minute observations | Portland reference gauge for Saco Bay; `ft MLLW`; measured | NOAA flags and provisional state retained; latest sample was fresh under a one-hour window |
| NOAA CO-OPS predictions `8418150` | HTTP 200; 7 high/low predictions | Portland astronomical tide guidance; predicted, not a beach observation | `H`/`L`, timestamp, unit and MLLW datum are required |
| NWS GYX grid `70,49` | HTTP 200; native grid response | Saco Bay coastal grid cell; modeled wave, period, wind and precipitation guidance | `validTime` intervals are preserved and bounded to the next 72 hours; no beach transformation |
| NWS marine zone `ANZ154` and alerts | HTTP 200; zone identity plus one active Small Craft Advisory | Coastal waters from Cape Elizabeth to Merrimack River, 25 NM; official reported product | Zone/alert is not a beach measurement or local inundation estimate |
| NDBC `44007` | Managed runtime connection failed with `Tunnel connection failed: 403 Forbidden` | Intended offshore Gulf of Maine observation; no station substitution made | No value is published when the source is unavailable |
| USGS Camp Ellis `432742070225401`, parameter `00065` | Managed runtime connection failed with `Tunnel connection failed: 403 Forbidden` | Intended native estuary gage-height observation | Native USGS units/datum remain distinct from Portland MLLW; no threshold transfer |
| USGS Cornish `01066000` | Same USGS API access blocker; no alternate source substituted | Intended upstream river context only | No discharge, stage, travel-time or compound-flood inference is made |
| NERACOOS M01 | Official ERDDAP metadata was readable through the public web path; data request is not reachable from the managed runtime | M01 Jordan Basin, approximately `43.4907,-67.8798`, Gulf of Maine offshore context; not Saco beach coverage | Metadata identifies native time-series data, nominal `PT10M` resolution and preliminary QC; station identity/geography must remain explicit |

NERACOOS metadata evidence: [M01_met_info](https://data.neracoos.org/erddap/info/M01_met/index.htmlTable).
The adapter targets the current configurable `M01_met` dataset and does not
assume that an offshore Gulf of Maine station is a local Saco Bay measurement.

The managed runtime also returned a connection-level 403 for the NERACOOS data
host. That is recorded as an execution-path blocker, not as proof that NERACOOS
itself is unavailable. A public-web qualification path independently retrieved
the catalog, metadata and representative observations; see the expanded archive
below.

## Expanded NERACOOS ERDDAP qualification

The public ERDDAP catalog endpoint returned 285 active dataset rows (the
286-row tabledap listing includes the `allDatasets` catalog dataset). The full
machine-readable inventory is archived at
[`neracoos-catalog-2026-12-12.json`](evidence/neracoos-catalog-2026-12-12.json).
Relevant catalog families include the two UNE Spotters, B01 Western Maine Shelf
wave/met/current products, M01 Jordan Basin meteorology, Hohonu Maine/New
Hampshire water-level gauges, Greenstream water levels, NOAA CO-OPS prediction
products, and regional model/catalog products. The connector does not hardcode
any of those identifiers.

Actual observation queries, not just catalog metadata, are archived at
[`neracoos-qualification-2026-12-12.json`](evidence/neracoos-qualification-2026-12-12.json):

| Dataset | Actual query result | Scientific qualification boundary |
|---|---|---|
| `UNE_SPOT_32787C` Camp Ellis | 144 rows from 2026-12-11 through 2026-12-12; latest `2026-12-12T12:35:10Z`; location range about 43.4367–43.4739 N, 70.3896–70.3467 W | Mixed Spotter sensor messages share a table; wave, wind-estimate, temperature and current fields are sparse by row. Preserve native variables and do not assume one hourly cadence. |
| `UNE_SPOT_32905C` Biddeford Pool | 141 rows; latest `2026-12-12T12:35:30Z`; location range about 43.4373–43.4980 N, 70.4457–70.3279 W | Same sparse multi-message structure; actual data coverage begins 2026-02-04 in captured metadata. |
| `B01_waves` Western Maine Shelf | 39 hourly rows; latest `2026-12-12T13:00:00Z`; 43.1794 N, 70.4267 W; metadata resolution `PT60M`, coverage begins 2002-10-02 | Significant wave height, dominant period and mean direction are native buoy observations; no local beach/runup transformation. |
| `B01_met` | 224 ten-minute rows; latest `2026-12-12T13:00:00Z`; metadata resolution `PT10M`, coverage begins 2001-07-09 | Wind speed/direction/gust and air temperature from native met instruments; preliminary/realtime QC remains source-owned. |
| `B01_surface_currents` | 39 hourly rows; latest `2026-12-12T13:00:00Z`; 2 m depth; metadata resolution `PT60M` | Current speed/direction retain native units and depth; no transport or sediment inference. |
| Hohonu Scarborough / Adams Point / Squamscott Mouth | 4,232 / 4,278 / 1,928 actual rows in the last-day queries; latest samples through `2026-12-12T13:24:55Z` | Water levels are NAVD88 meters/feet where declared; Adams and Squamscott include QARTOD flags, with an observed initial Squamscott flag of `4` and latest flag `1`. |
| `USGS_tide_Saco_ME` | Catalog metadata exists, but the requested TableDAP data URL returned HTTP 404 | Catalog presence is not data availability; keep this dataset unavailable and retain NOAA/USGS source qualification separately. |

The metadata records retain locations, historical coverage where published,
native units, instruments, vertical references, processing/QC language, gaps or
deployment history, dataset-specific licenses and source URLs. NERACOOS data
are generally preliminary or source-owned, and some datasets expose local-file
provenance or do not publish complete coverage/interval metadata. These are
qualification boundaries, not filled-in assumptions.

### Reusable connector

[`neracoos_erddap.py`](../../scripts/neracoos_erddap.py) provides a generic
`ERDDAPConnector` for catalog discovery, metadata/variable discovery, TableDAP
and GridDAP, CSV/JSON/NetCDF response handling, time-range constraints,
incremental queries, bounded historical backfill, epoch/ISO timestamp
normalization, configurable QARTOD/QC filtering, deterministic deduplication,
SHA-256 provenance, bounded in-memory caching, retry/backoff for 429/5xx and
explicit unavailable/missing/stale/malformed outcomes. It is transport-injected
in tests and has no scheduler, persistent store or production integration.

UNE licensing, Box-versus-ERDDAP findings and the nomogram scientific review are
in [`neracoos-nomogram-and-une-licensing-2026-12-12.md`](evidence/neracoos-nomogram-and-une-licensing-2026-12-12.md).

Private Drive copies of the newly acquired archives (each under 20 MiB) were
verified on upload:

- catalog archive: private access-controlled research record (provider URL intentionally omitted)
- qualification archive: private access-controlled research record (provider URL intentionally omitted)
- nomogram and UNE licensing record: private access-controlled research record (provider URL intentionally omitted)

## Implemented reusable handoff

[`coastal_operational_adapters.py`](../../scripts/coastal_operational_adapters.py)
provides isolated, dependency-free parsers/fetch boundaries for:

- NOAA CO-OPS water levels and high/low predictions;
- NWS native GYX grid intervals, marine-zone identity and active alerts;
- NDBC standard meteorological text;
- USGS OGC continuous observations for station/parameter-specific requests;
- NERACOOS ERDDAP table responses with configured native units.

Every normalized record carries source and station identity, UTC time,
retrieval time, value/unit, vertical reference, quality state, provenance,
role, and schema version. Source envelopes also carry geography, freshness,
quality checks, and an explicit status of `available`, `stale`, `missing`,
`malformed`, or `unavailable`.

`recover_last_known_good()` provides bounded recovery only after a failed
attempt. It marks the retained result `stale`, records the origin and age, and
refuses expired or absent prior results. It is not connected to production
refreshes in this task.

## Tests

[`test_coastal_operational_adapters.py`](../../tests/test_coastal_operational_adapters.py)
contains 14 deterministic tests covering:

- station, datum, role and unit applicability;
- malformed, missing, future/stale and provisional data;
- native NWS intervals and alert products;
- NDBC, USGS and NERACOOS representative parsing;
- source-specific fetch failure isolation;
- bounded last-known-good recovery and expiry;
- generic ERDDAP catalog/metadata discovery, TableDAP/GridDAP, CSV/JSON/NetCDF,
  incremental/backfill queries, QC filtering, deduplication, timestamp
  normalization, provenance, cache bounds, retry and malformed-response paths.

[`qualify_operational_sources.py`](../../scripts/qualify_operational_sources.py)
is a read-only evidence runner. It writes only the task evidence artifact and
never updates `data/`, `dist/`, Workers, D1, schedules, subscribers or
notifications.

## Guardrails and limitations

- Portland `12/13/14 ft MLLW` thresholds remain station-scoped and are not applied to USGS, NDBC, NERACOOS, NWS grid, marine-zone, or beach values.
- Offshore buoy and NERACOOS observations remain offshore context; they are not breaking-wave, runup, flood-depth, or property-impact measurements.
- The USGS Camp Ellis value remains native gage height; Cornish remains upstream context. No datum conversion, tidal lag, discharge forecast, or compound-risk model was added.
- No paid source, proxy, new schedule, production write, notification, Worker/D1 change, frontend change, or deployment was made.
- This is an adapter and evidence handoff, not a release claim or a complete application integration.

## Coordination register blocker

The requested master register `ops/project-coordination` was not accessible in
this environment: the linked GitHub account has no repository by that exact
identity, and the accessible ChatGPT Space listing/search returned no matching
Space or Page. The assignment file and branch were verified in
`nycguy/saco-coast-watch`, but no substitute register was edited and no
unverified coordination checkpoint is claimed. A coordinator with access to
that register must apply the task-only update using the final branch/blob SHA.
