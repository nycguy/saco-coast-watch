# GIS-004 Phase IV Resume

## Completed checkpoint

Phase IV acquired and qualified current authoritative water geometry, NOAA ENC chart-vector bathymetry, NOAA CO-OPS datum and benchmark metadata, USGS Camp Ellis observation metadata, NOAA VDatum modeled crosswalk samples, and current NWS GYX RR9 forcing evidence. The complete evidence archive is preserved privately under the GIS-004 20 MiB manifest.

The authoritative geometry gate passed. The continuous local bathymetry, common vertical reference, and independent dynamic validation gates remain closed. The synthetic benchmark passed; no actual dynamic forecast or hindcast was generated.

## Exact next prerequisites

1. Recover or acquire a continuous local nearshore/offshore bathymetric surface intersecting the full computational domain, with source date, uncertainty, horizontal reference, and vertical reference retained.
2. Establish the Camp Ellis sensor-zero relationship through a defensible benchmark or agency documentation, or qualify a calibrated local alternative.
3. Acquire independent observed water levels, inundation extents, high-water marks, or other event evidence suitable for calibration and validation.
4. Re-materialize the existing Phase III terrain package when a future task requires rerunning the geographic smoke test; do not reacquire the source package unnecessarily.
5. Only after those gates pass, run a bounded SFINCS or equivalent actual-data test with explicit friction, boundary forcing, mass balance, calibration, validation, and uncertainty reporting.

## Restrictions

Remain on the research branch. Do not alter production `main`, deployed application assets, notifications, schedules, subscribers, Workers, D1, or paid services. Keep all newly acquired raw research data private and chunked no larger than 20 MiB.
