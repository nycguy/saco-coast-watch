# Wave Intelligence Checkpoint — 2026-12-11

## Package

WP5 — bounded expanded wave intelligence and qualified Hampton comparison.

## Source validation

The authoritative NWS GYX/70,49 grid endpoint was checked read-only on
2026-12-11. Its response supplied a coverage polygon, update time, native
wave-height intervals in metres, wave-period intervals in seconds and a
secondary period field. Direction, primary-swell, wind-wave and partition
fields were empty in the observed response. NDBC 44007 remains the existing
offshore observation source with field-specific timestamps, height, periods and
direction.

## Selected implementation

`scripts/build_wave_intelligence.py` validates and normalizes an optional
captured NWS grid response. It preserves native intervals, converts metres to
feet only as a displayed unit conversion, applies a bounded 72-hour horizon,
retains the grid polygon and reports stale, malformed, missing and unsupported
fields explicitly. The coastal-intelligence builder and reader expose the
optional data through a progressively disclosed mobile-friendly panel titled
“NWS Coastal Grid Wave Guidance”. Each field remains a separate lane.

## Scientific boundary

The grid product is labeled coastal-grid guidance, not a beach breaking-wave
forecast. No beach-specific wave height, transformation, runup, setup, energy
flux, flood depth or hazard score is derived. Zero-valued source guidance is
preserved as a value, while absent directional and partition fields remain
unavailable. The ten requested beach profiles, including Hampton Beach, remain
qualitative explanations of orientation, sheltering, jetties, bathymetry,
tide, surge, setup and runup—not local ratings.

## Alternatives rejected

- NWS grid direction and swell/wind-wave components were not invented from
  empty fields.
- NOMADS/WaveWatch and nearshore model integration remains gated because the
  research evidence did not establish an operational, station-equivalent,
  zero-cost endpoint with verified applicability.
- Offshore energy-flux and runup calculations remain research-only because
  depth, spectral applicability and local calibration are not established.

## Acceptance evidence

- `tests/test_build_wave_intelligence.py`: 7 deterministic tests for native
  fields, zero values, unsupported fields, stale/future/malformed coverage,
  duplicate intervals, units, horizons and missing files.
- `tests/coastal_intelligence_smoke.py`: assembled desktop/mobile reader
  assertion for the optional grid panel.
- Read-only NWS endpoint response retained as a source-validation finding;
  no production collector or schedule was changed.

## Next gate

WP6 evaluates MGS historical shoreline proxies, USGS 3DEP metadata and any
official hazard layers. Geometry, CRS, source rights, lazy loading and map
budget gates must pass before any layer is exposed as geographic intelligence.
