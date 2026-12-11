# Data Connector Contracts and Failure Rules

Canonical source attempts and raw/semantic evidence are in source-catalog-v2.csv, data-source-catalog.csv and evidence/completion. Metadata-only retrievals are not operational integrations. Fields not established are explicit blockers rather than inferred values.

| Connector | Validation and normalization | Freshness/horizon and failure |
|---|---|---|
| CO-OPS observations8418150 | six-minute UTC, ftMLLW, quality/flags; numeric sentinels rejected |45min current interpretation; retain QA flags and preliminary status; stale is not zero |
| CO-OPS tide predictions | UTC valid times, explicit datum/units and interval | Predictions are deterministic astronomical projections; acquisition age and horizon distinct; no surge implication |
| OFS point guidance | preserve exact request, source/model identity; run issue nullable until authoritative | Recent API request in first cohort was retrospective; no advance-skill eligibility. Stop at actual future series horizon |
| RR9/GYX | exact site block, issuance and hourly valid times, ftMLLW, long-swell limitation | Fail missing/malformed site; preserve elapsed hours only as context; no inferred components |
| NDBC44007 | field-specific timestamps; WVHTm, DPD/APDs, MWDdegTrue; m/s conversion explicit |60min sea-state current criterion; latest missing wave does not erase prior fresh wave; MM/999 missing |
| NWS point/grid/hourly | discover grid/zone from selected reference; native units and ISO-duration intervals |6h acquisition/source-age proposal, actual forecast valid intervals gate; null directions remain missing |
| CWF/ANZ154 | parse zone boundary and named local-time intervals conservatively; preserve original text | Source issue/expiry and zone interval required; ambiguous text stays text, not invented hourly points |
| USGS OGCv1 | station01066000, codes00060/00065, cfs/ft, station gage datum, qualifiers |15min sampled cohort;60min proposed fresh threshold, observed latency reported separately; bounded datetime and pagination required |
| NWPS | CNHM1 metadata/stageflow; units, categories, sentinel checks | forecast -999/year0001 is unavailable regardless of advertised routine issuance; no inferred flood ending |
| Maine MHB | management/site identifiers and reference points only | Static metadata, not advisory state; monitoring season and sample latency remain unknown |
| MGS shoreline | EPSG4326 request; retain source proxy/date/uncertainty and original geometry | Historical/planning context only; no current shoreline or future erosion extrapolation |
| 3DEP | one-meter bare-earth tiles, project/date, horizontal/vertical CRS from exact tile metadata | Metadata acquired, no terrain model run; no MLLW conversion from generic datum assumption |

Freshness cutoffs above reuse existing operational practice where available and are interpretation gates, not source SLAs. Sample latency must be measured over multiple cycles/seasons before promising delivery. HTTP ACAO headers record server evidence; signed-in browser success, preflight and throttling differ. Browser-direct use requires production-origin CORS test or an existing collector path. A collector must back off429/503 with capped retries, honorRetry-After, use identifying User-Agent, enforce byte/row/time caps and allowlisted redirected/pagination hosts, and preserve failed-attempt metadata without secrets.

No numeric public API quota was established for many federal services; “public/free” never means unlimited. Centralize new collectors, cache immutable results and keep visitor counts out of upstream acquisition demand. Documentation-source license does not grant imagery rights. Federal numerical data is generally public domain, but third-party attributions and specific data-use terms must travel with each dataset. MGS item explicitly says public use/user assumes risk. MHB/advisory camera licenses are not cleared: link official source, withhold copying/notification claims pending permission.

JSON Schemas under ../schemas are proposed versioned interfaces, not deployed API changes. measurements require geographic/temporal/datum identity, nullable values and explicit statuses. official_forecast requires genuine issuance in semantic validation; model updateTime cannot be silently renamed issuance. forecast-run keeps nominal cycle, actual issuance, first captured time and publication time separately. A retrospective archive can support retrospective science with accurate labels but is excluded from operational out-of-sample claims.
