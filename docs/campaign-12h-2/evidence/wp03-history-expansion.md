# WP03 evidence — historical event expansion

The provenance-first seed now contains seven reviewed event dossiers: April 2007, October 2012, January 4 2018, March 2018, December 2022, January 10 2024 and January 13 2024.

## Newly added authoritative records

| Event | Portland station 8418150 observation | Source response SHA-256 | Coverage boundary |
|---|---:|---|---|
| January 4, 2018 | 13.683 ft MLLW at 17:30 UTC | `05f7886d2e7b809058bce477ca00a3e76c18bcd94049666f3c72f66c17f48446` | CO-OPS observation plus NCEI regional reports; no local beach depth |
| January 10, 2024 | 13.834 ft MLLW at 13:42 UTC | `b841d6130f6199db4b6012b770fa022ddafc06796acdaab4e9f68bf95960afb9` | CO-OPS observation plus NWS context; no beach-specific time series |
| January 13, 2024 | 14.572 ft MLLW at 17:06 UTC | `a8e3d9024b613d51b033838c6d47ab8e2d61234cb8623a3d714d4e9ab2ddc2ec` | CO-OPS observation plus NWS context; no beach-specific time series |

The query used NOAA CO-OPS `water_level`, station `8418150`, datum `MLLW`, English units and UTC. The peak values are same-station observations, not forecasts and not local Saco elevations. NCEI and NWS narrative records remain `official_report` evidence; their regional impact language is not relabeled as a beach measurement.

## Application behavior

The existing searchable historical library now exposes the seven records when the scheduled history publication rebuilds from the seed. Event cards retain evidence roles, completeness notes, and up to three safe HTTPS source links. The library still does not synthesize charts or local exposure from the Portland gauge, and no advance forecast series was backfilled from retrospective model output.

Tests: `tests/test_build_historical_library.py`, `tests/test_capture_history.py`, `tests/coastal_intelligence_smoke.py`. Full qualification passed at 249 Python tests, 255 Node/Worker tests, artifact checks, and six-width Chromium browser suites.
