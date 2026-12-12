# FCST-001 test register

Focused deterministic validation covers:

- issued-time and native valid-interval preservation;
- pre-issuance points, late captures, malformed data, duplicate points and duplicate runs;
- archive byte/retention caps and atomic deduplication;
- source, station, geography, variable, unit, datum and quality compatibility;
- interval matching, negative lead rejection and non-realtime exclusion;
- lead bands, event peaks, peak timing, threshold contingency counts and descriptive uncertainty;
- insufficient-sample gating and explicit no-accuracy status.

The focused command `python3 -m unittest tests/test_forecast_archive.py tests/test_build_forecast_archive.py tests/test_forecast_verification.py -v` passed 22 tests on 2026-12-12 after the event/uncertainty extension. The live grid capture produced 12 native intervals and passed archive validation. It is one real run, not a forecast cohort.

Known limits: no physical device test, no production workflow dispatch, no recurring capture, no station-equivalent Portland/Camp Ellis pair, and no statistical skill claim.
