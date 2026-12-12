# FCST-001 owner report — issued forecast archive and verification foundation

Date: 2026-12-12  
Baseline: `4175725806493806644e5b38c4150eb18bbc7f89` / assigned branch baseline `5454700ced2ed54db431a7acf7eb443ef4700fa4`  
Scope: isolated research branch `research/coastal-forecast-verification`

## Outcome

FCST-001 has a working, tested, fail-closed archive and verification foundation with actual authoritative NWS captures. The scientific maturity is a bounded research foundation, not operational forecast skill. The capture is deliberately insufficient for accuracy claims.

## Actual acquisition and preservation

On 2026-12-12, the NWS GYX grid endpoint returned 238,659 bytes with `updateTime=2026-12-12T11:19:10Z`; the normalized wave-height run contains 12 native valid intervals and raw SHA-256 `b955f4aa3d49db640fd72ef7bec27dcbf84238f0b4b53beb1fb4d9ac68bee3ee`. The NWS API RR9 product issued at `2026-12-12T12:12:00Z` was captured at 11,263 bytes with SHA-256 `2fcaacfb03e7b3f2cd945d59fc062ba090feaa27356b2815e5a4684f40a1527b`; its actual text includes Portland and Camp Ellis total-water tables. These source objects and the product index were uploaded to owner-only Drive and independently re-read with matching provider sizes and hashes. See the machine-readable source and archive manifests.

The RR9 tables are retained as issued total-water guidance. Camp Ellis remains native NWS/RR9 reference context; no conversion to Portland MLLW, terrain, road flooding or wave-runup impact is made. CO-OPS astronomical predictions, hindcasts, reanalysis and retrospective model outputs remain explicitly excluded from the issued-forecast cohort.

## Implementation

`scripts/forecast_archive.py` provides bounded HTTPS capture, NWS native interval parsing, raw hashing, atomic storage, retention and deduplication. `scripts/build_forecast_archive.py` validates identity, issue/capture/valid ordering, pre-issuance points, role and archive health. `scripts/forecast_verification.py` now provides compatible pair matching, 6/12/24/48/72-hour lead bands, run-level peak magnitude and timing summaries, optional threshold contingency counts, descriptive normal-approximation uncertainty and an insufficient-sample gate.

## Honest verification result

The pair inventory is `insufficient_sample`: 1 actual grid run, 0 distinct eligible station-equivalent runs, 0 compatible pairs, 0 independent days and 0 events. No MAE/RMSE/bias, peak error, timing accuracy, threshold skill, hit rate, false-alarm rate or early-warning claim is published. The existing deterministic fixture checks exercise those code paths but are labeled synthetic and are not evidence of skill.

## Validation and restrictions

The focused archive/verification suite passed 22 tests. No production deployment, recurring schedule, acceptance cohort, Worker/D1, subscriber, notification, billing or UI change was made. The branch adds only research code, tests and `docs/forecast-verification` artifacts.

Remaining blockers are a sustained as-issued capture cohort, station-equivalent observations with datum/quality provenance, independent event holdout, source revision accounting and owner approval for any future prospective cadence. The next executable step is a separately authorized bounded collection experiment; this assignment does not enable it.
