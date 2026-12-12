# UNE-001: Local Monitoring Scientific Qualification and Reuse Readiness

Status: research checkpoint complete, not production or release qualified  
Branch: `research/coastal-une-source-qualification`  
Baseline: `1e2e2d588d060c1097cbd69a0604f167ab1f4ec8`  
Execution date: 2026-12-12 UTC

## Executive result

UNE-001 recovered and profiled the existing private UNE archive without bulk reacquisition. The four UNE packages used for this task matched the DATA-003 SHA-256 ledger and passed archive integrity checks. The profile covered 9 stations, 2,467 CSV files and 1,052,460 source rows. After treating daily files as the QC-bearing representation and monthly files as overlapping delivery copies, the archive contains 532,624 unique daily timestamps and 518,216 daily/monthly timestamp overlaps.

The data are scientifically useful for research, but the recovered UNE Box exports are not cleared for public redistribution or automated production acquisition. The only immediately reusable public path identified is the NERACOOS ERDDAP publication for the two UNE Spotter datasets, subject to its displayed license, attribution, disclaimer and rate-limited service use. Ram Island weather, radar, Marsh and BlueSonde records remain permission-gated.

No raw UNE values, raw rows, private Drive identifiers or restricted derived products were committed to GitHub. A compact public-safe summary contains aggregate coverage, units, station metadata, QC counts, hashes and reuse decisions. The full structural profile remains private.

## Recovered source evidence

| Package | Bytes | SHA-256 | Chunks |
|---|---:|---|---:|
| `package-a-une-metadata.zip` | 243,214 | `71390085968d3c4045d9d37dfc8e28bcea9cb0debe7670b2e67050f38c736d6e` | 1 |
| `package-b-une-wave.zip` | 6,912,397 | `b3e8bc73f0c08cf7ac32ed2ea67d3d3fab58d05f69be95dc2d42ee3275fe3113` | 1 |
| `package-c-une-weather-radar.zip` | 12,096,656 | `2de0cd82a49c74ef00f27989c0955f3f98d86197dc4d9988cb0719ac458eeafd` | 1 |
| `package-d-une-marsh-bluesonde.zip` | 25,831,738 | `093c11f630c7ec117f552df79505e2c41eedea271a24fe8245f957f2da6d471b` | 2 |

All chunks were independently downloaded from the existing private Drive objects, matched the DATA-003 checksum ledger, and were reassembled before profiling. No source archive was reacquired.

## Station-level coverage and applicability

Coordinates are source metadata in WGS84. Times in the recovered CSVs carry an Eastern Time offset and were normalized to UTC for comparison while retaining the source offset in the ingestion contract.

| Station | Role | Preferred records | Coverage / cadence | Monthly overlap | Initial qualification |
|---|---|---:|---|---:|---|
| `Spotter_RamIsland` | Camp Ellis wave, current, temperature, oxygen, pressure | 37,887 daily timestamps | 2025-11-01 to 2026-12-11; 900 s median | 36,927 | QC-bearing research candidate; source permission required |
| `Spotter_BiddefordPool` | Biddeford Pool wave, current, temperature, pressure | 29,242 daily timestamps | 2026-02-04 to 2026-12-11; 900 s median | 28,282 | QC-bearing research candidate; source permission required |
| `Ram_Island` | Marine weather | 132,117 daily timestamps | 2025-09-02 to 2026-12-11; 300 s median | 129,237 | QC-bearing research candidate; known sensor periods require filtering |
| `Marsh` | Marsh water level, water/weather support | 272,732 daily timestamps | 2025-05-01 to 2026-12-11; 180 s median | 266,972 | Water-level research candidate; datum unresolved |
| `Radar_RamIsland` | Calibrated X-band wave estimate | 1,603 scans | 5 export files; metadata describes approximately hourly scans | n/a | Not QC-qualified; calibrated derived estimate and permission-gated |
| `BlueSonde_JordanPoint` | Saco River water quality | 21,895 daily timestamps | 2026-04-22 to 2026-12-11; 900 s median | 20,935 | QC-bearing research candidate; permission required |
| `BlueSonde_OOB` | Old Orchard Beach water quality | 11,371 daily timestamps | 2026-08-14 to 2026-12-11; 900 s median | 10,412 | QC-bearing research candidate; permission required |
| `BlueSonde_WoodIsland` | Wood Island water quality | 17,011 daily timestamps | 2026-06-08 to 2026-12-11; 900 s median | 16,042 | QC-bearing research candidate; permission required |
| `BlueSonde_GRB` | Goose Rocks Beach water quality | 10,369 daily timestamps | 2026-08-25 to 2026-12-11; 900 s median | 9,409 | QC-bearing research candidate; permission required |

The archive is geographically applicable to Saco Bay and adjacent southern Maine waters. It is not a complete flood forcing or datum package. In particular, a local marsh water level must not be compared directly with Portland's 12/13/14 ft MLLW thresholds, and no Camp Ellis sensor-zero tie was established by this task.

## Variable and QC qualification

The source metadata provide native units, sensor identity and deployment context. The ingestion rule is deliberately conservative: a numeric value is promoted only when its source variable QC flag is `1`. Flags `2`, `3`, `4` and `9`, missing QC columns, nonnumeric values and malformed timestamps remain visible as provenance but are not promoted.

Key findings:

- The two Spotters provide wave height in metres, periods in seconds, directions in degrees, current speed in cm/s, current direction in degrees toward, temperatures in °C, dissolved oxygen in mg/L, oxygen saturation in percent and pressure in hPa. Current and subsurface variables have substantial missing intervals, as expected from sensor availability and deployment history.
- Spotter metadata identify known bad periods, including post-deployment sensor adjustment, mooring disturbance and periods when a buoy was out of the water. These periods remain in the private profile and must be masked by variable and time interval, not deleted without provenance.
- Ram Island weather provides temperature, wind speed and gust in m/s, wind direction in degrees, solar radiation in W/m², PAR in µmol/m²/s, rain in mm, dew point in °C, relative humidity in percent and battery voltage. The source notes a 2026-12-02 correction for historical solar/PAR column naming and a known rain-gauge period from 2026-06-01 through 2026-10-09 14:00.
- Marsh water level is reported in metres, but the recovered metadata do not establish a vertical datum or a sensor-zero relationship to Camp Ellis or Portland. The daily profile contains 165,455 nonmissing water-level rows, 165,167 QC-1 rows, 288 QC-4 rows and 107,277 QC-9/missing rows before any station-specific filtering. This is a measurement-quality result, not a flood-datum qualification.
- The radar export contains wave height, peak period, wave direction, `wind_ok` and `rain_ok` indicators. It has no variable QC columns, so the generic QC-1 promotion rule correctly yields zero qualified values. The metadata describe a frozen calibration fitted to the Spotter record; the radar therefore remains a derived, calibration-dependent product rather than an independent observation.
- BlueSonde records provide temperature, conductivity, actual conductivity, dissolved oxygen, oxygen saturation, salinity, turbidity and station-specific chlorophyll or tryptophan. The source notes an out-of-water filter based on conductivity and a tryptophan negative offset/drift caveat. Those rules must remain attached to the data contract.
- Monthly exports generally lack QC columns and overlap daily exports. They are not independent observations and are not promoted over the daily QC-bearing records.

## Reproducible profiling and ingestion

Added software:

- `scripts/qualify_une_archives.py` walks authorized local copies, profiles each CSV, records file hashes, schema, timestamp validity, UTC coverage, duplicate/conflict counts, variable units, missingness, numeric parseability, QC counts, daily/monthly overlap and station metadata. It never emits measurement values.
- `scripts/build_une_qualification_evidence.py` converts the private structural profile into a compact public-safe evidence summary. It excludes raw rows, measurement values, private provider identifiers and value-level derivatives.
- `tests/test_une_qualification.py` covers daily/monthly duplicate separation, QC promotion, offset-bearing timestamp handling, naive timestamp rejection and the no-values public-summary boundary.

Executed checks:

- Private profile: 9 stations, 2,467 files and 1,052,460 rows processed.
- Archive hashes: all four UNE package hashes matched the existing DATA-003 ledger.
- ZIP integrity: packages A through D passed `unzip -t`; extracted CSV trees were profiled.
- Unit tests: `python -m unittest tests/test_une_qualification.py -v`, 2 tests passed.
- Syntax: `python -m py_compile scripts/qualify_une_archives.py scripts/build_une_qualification_evidence.py` passed.
- Public-safe summary generation completed at 72,141 bytes before commit.

The full repository `validate-local.sh` gate was not run in this scratch execution because the environment did not contain a checkout of the complete repository. The targeted deterministic qualification tests and actual private archive profile were run locally; the remote branch remains research-only and no deployment workflow was invoked.

## Rights, attribution and acquisition decision

| Source | Current evidence | UNE-001 decision |
|---|---|---|
| Recovered UNE Box exports | Station READMEs and metadata provide attribution and QC notes but no machine-readable redistribution grant | Keep private; no raw or derived public release; no automated acquisition until written permission |
| NERACOOS ERDDAP `UNE_SPOT_32787C` and `UNE_SPOT_32905C` | ERDDAP metadata display a free-use/free-redistribution license with accuracy and legal-use disclaimers, institution and contributor metadata | Public candidate path, subject to attribution, disclaimer retention, rate limiting and live metadata checks |
| Sofar service/API | Current Sofar terms restrict reproduction/distribution of service materials and the API documents limits for shared, unregistered Spotters | Do not use the Sofar service as the SacoCast operational source without explicit confirmation; prefer the NERACOOS ERDDAP publication |
| Ram weather, radar, Marsh and BlueSonde | Recovered documentation requests attribution but does not establish redistribution or automation permission | Permission-gated research only |

Reference pages reviewed on 2026-12-12:

- NERACOOS ERDDAP Spotter metadata: `https://data.neracoos.org/erddap/info/UNE_SPOT_32787C/index.htmlTable` and `https://data.neracoos.org/erddap/info/UNE_SPOT_32905C/index.html`
- NERACOOS ERDDAP service documentation: `https://data.neracoos.org/erddap/index.html`
- Sofar terms: `https://www.sofarocean.com/legal/terms-of-use`
- Sofar historical-data documentation: `https://docs.sofarocean.com/spotter-and-smart-mooring/spotter-data/wave-data`

## Integration readiness and blockers

The implementation contract is ready for a future authorized adapter, but the sources are not ready for production integration.

Required gates:

1. Written permission from the UNE data custodian for automated access, retention, public display, redistribution and derived products for each non-NERACOOS station family.
2. A source-specific attribution and disclaimer record, including whether attribution must remain at station, dataset and product levels.
3. A bounded refresh policy with rate limits, conditional requests, source health telemetry, stale-data behavior and no replacement of missing data with zero.
4. Daily/monthly deduplication, UTC normalization with original offset retention, QC-1 promotion and variable-specific known-bad-period masking.
5. A documented vertical datum and sensor-zero relationship for Marsh water level before any comparison with Camp Ellis or Portland water levels.
6. Independent calibration/validation for radar-derived wave estimates and any cross-station use of water-quality or weather variables.

Until those gates pass, UNE data must not enter production Pages data, Worker/D1, notifications, schedules or public downloads. The draft permission inquiry is committed separately and was not sent.

## Durable artifacts

- Public-safe machine-readable evidence: `docs/research/une-data-acquisition/UNE-001-QUALIFICATION-SUMMARY.json`
- Reproducible profiler and evidence builder under `scripts/`
- Deterministic tests under `tests/test_une_qualification.py`
- Permission inquiry draft: `docs/research/une-data-acquisition/UNE-001-PERMISSION-REQUEST-DRAFT.md`
- Full value-free structural profile preserved in the existing private SacoCast Research Data Drive; its provider object and checksum are recorded in the private handoff, not this public report.

