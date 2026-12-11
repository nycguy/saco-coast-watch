# WP01/WP02 evidence — bounded archive and verification readiness

Captured at `2026-12-11T12:14:13Z` UTC by `scripts/forecast_archive.py` from the authoritative NWS API:

- Source: `https://api.weather.gov/gridpoints/GYX/70,49`
- Product: `nws-gyx-grid-70-49-wave-height`
- NWS update/issue time: `2026-12-11T11:27:38Z`
- Native variable: `waveHeight`; native unit metres (`wmoUnit:m`, normalized as `m`)
- Geographic identity: `GYX/70,49` coastal grid; not an individual beach or gauge
- Captured points: 13, preserving the source `validTime` intervals and values
- Raw response SHA-256: `093cf609f8c6aba1454eb886cdc2652225f1672d8a30912d5c93bc11bbe2443a`
- Normalized archive size: 2,455 bytes; configured maximum: 25 MiB

The run validates structurally but is explicitly not operationally eligible: the response was first captured after its earliest valid interval and contains two intervals before the NWS update time. Those values are retained for provenance, while the validator marks the run late and ineligible. This is the intended fail-closed behavior and demonstrates that one live capture is not misreported as a continuous archive.

The new verification pipeline matches only compatible geography, variable, unit, datum and quality strata; excludes retrospective runs; deduplicates pairs; reports lead bins and missing observations; and labels results `insufficient_sample` until independent-day coverage reaches the configured threshold. No forecast accuracy statistic is claimed from this capture.

Implementation: `scripts/forecast_archive.py`, `scripts/forecast_verification.py`. Focused tests: `tests/test_forecast_archive.py`, `tests/test_forecast_verification.py`, and the pre-issuance guard in `tests/test_build_forecast_archive.py`.
