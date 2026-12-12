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

FCST-002 adds `tests/test_prospective_forecast_collection.py`. The focused
command `python3 -m unittest tests/test_prospective_forecast_collection.py
tests/test_forecast_archive.py tests/test_forecast_verification.py -v` passed
17 tests on 2026-12-12. It covers native RR9 parsing, NOAA observation quality
and datum retention, HTTPS/response caps, one-retry behavior, atomic evidence,
checksum verification, incompatible-pair rejection and three-failure stop
behavior. The actual FCST-002 run captured two issued products and 139 NOAA
observations and independently verified the private raw bundle. The research
workflow is manual-only because GitHub scheduled workflows are evaluated from
the default branch; no production schedule was added.
