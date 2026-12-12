# SCI-001: Targeted continuous bathymetry and local vertical-reference resolution

This branch records the SCI-001 research checkpoint for Saco Pilot 01. It is
research-only. It does not change SacoCast production, `main`, Workers, D1,
schedules, subscribers, notifications, or deployment workflows.

Start with [`01-OWNER-REPORT.md`](01-OWNER-REPORT.md), then review the
machine-readable [`02-SOURCE-QUALIFICATION.json`](02-SOURCE-QUALIFICATION.json)
and [`03-COVERAGE-AUDIT.json`](03-COVERAGE-AUDIT.json). The reproducible
coverage calculation is in `scripts/qualify_sci001.py` and its deterministic
contract tests are in `tests/test_sci001.py`.

The principal finding is positive but bounded: NOAA NCEI W00449 supplies new
1 m MLLW BAG data in a limited Saco River/nearshore footprint, and H12726
supplies new 4 m MLLW BAG data offshore. Together they cover approximately
21.93% of the computational domain by valid BAG cells, while W00449 covers
approximately 2.70% of the primary AOI. The continuous land-to-seabed gate
therefore remains closed.
