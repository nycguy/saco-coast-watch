# WP01/WP02 evidence — interval-aware verification

Forecast archive normalization now preserves `valid_at` and `valid_end` from native NWS ISO8601 valid intervals. Verification matches an observation inside the interval rather than treating a multi-hour value as an instantaneous boundary observation; interval mismatches are counted separately and lead time remains anchored to interval start. The deterministic archive/verification suite ran 19 tests, including valid-end preservation and an observation inside a native interval.

This improves time semantics and archive eligibility: any pre-issuance point now makes a run ineligible even when later points are timely. It does not create an issued forecast cohort, station-equivalent observations, uncertainty intervals, peak-error statistics, or operational forecast skill. Revision accounting, source identity hardening and continuous archival remain open.
