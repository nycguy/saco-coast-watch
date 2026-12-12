# FCST-001 owner report — issued forecast archive and verification foundation

Date: 2026-12-12 UTC  
Branch: `research/coastal-forecast-verification`  
Baseline: `4175725806493806644e5b38c4150eb18bbc7f89`

## Result

This checkpoint completes the reproducible foundation and a bounded actual-data
capture. It does not qualify a historical issued-forecast archive or forecast
skill. Two real current NWS products were captured: one GYX native wave grid
run and one Gray RR9 Camp Ellis total-water run. Both raw responses were
preserved in the private SacoCast Research Data Drive and independently
retrieved by size and SHA-256. The capture files are all below 20 MiB, and the
reusable capture module enforces the qualified 20 MiB maximum for future
ordered chunks.

The Portland CO-OPS request returned 367 observations and 480 astronomical
predictions. Both were preserved privately. Predictions are explicitly not
forecasts. The Portland observations do not match GYX waveHeight by geographic
identity or variable. Camp Ellis RR9 is point-specific total water in ft MLLW,
while the available Camp Ellis observation source remains native/unresolved;
no cross-datum pair was made.

## Delivered work

- `scripts/forecast_capture.py`: atomic raw capture, whole-file SHA-256,
  ordered bounded chunk manifest and 20 MiB hard cap.
- `scripts/forecast_archive.py` and `scripts/build_forecast_archive.py`:
  immutable issued-run identity, native valid intervals, duplicate and
  pre-issuance rejection, late-capture and retrospective eligibility gates,
  bounded retention and archive health.
- `scripts/forecast_verification.py`: identity/unit/datum/quality matching,
  0/6/12/24/48/72-hour lead bands, leakage rejection, descriptive metrics,
  explicit-event peak magnitude/timing checks, threshold contingency counts and
  uncertainty summary. These functions return `insufficient_sample` or
  `descriptive_only`; they do not imply operational skill.
- `docs/forecast-verification/FCST-001-SOURCE-REGISTER.json` and
  `FCST-001-PAIR-INVENTORY.json`: source role, actual bytes, hashes, Drive
  retrieval verification, coverage and rejection accounting.

## Actual evidence

| Source | Actual evidence | Eligible pairs |
|---|---:|---:|
| NWS GYX/70,49 waveHeight | 1 run / 12 native intervals | 0; late capture and not a gauge/beach forecast |
| NWS Gray RR9 Camp Ellis | 1 issued run / 72 hourly values | 0; no qualified independent Camp Ellis observation pair |
| NOAA CO-OPS Portland observations | 367 rows | 0; water-level observation does not match GYX waveHeight |
| NOAA CO-OPS Portland predictions | 480 rows | excluded; astronomical prediction |
| NDBC 44007 | HTTP 403, no bytes | 0 |

No MAE, RMSE, bias, peak error, timing error, threshold hit rate, false-alarm
rate or confidence interval is reported from this evidence.

## Prospective capture and cost boundary

The capture code is suitable for a later manually approved or local dry-run
workflow. A safe proposal is 6-hourly collection of the GYX grid and RR9
product, with a 90-day rolling archive, 500-run cap, 25 MiB normalized archive
cap, bounded request size, atomic write, deduplication and one retry. That is a
proposal only: no recurring schedule, GitHub workflow, production data path,
notification, Worker/D1 or deployment was enabled by FCST-001. At the current
capture sizes, free private Drive retention is negligible; future larger
artifacts must use ordered chunks no larger than 20 MiB and independent
retrieval checks.

## Scientific status and blockers

Status: `checkpoint_completed_partial_scope` / `insufficient_sample`.

The genuine blockers are the lack of a demonstrated free historical as-issued
archive with original issue times, the late nature of current captures for
prospective scoring, NDBC access denial in this execution, and unresolved
Camp Ellis observation datum/reference compatibility. Retrospective model
outputs, hindcasts, reanalysis and astronomical predictions must not be used
to fill those gaps. A future collection phase needs separate approval and
independent event coverage before any accuracy or flood-threshold performance
claim.

## Validation

Targeted FCST-001 tests: **26 passed**. They cover raw capture/chunk hashes,
atomic writes, byte caps, issue/valid ordering, duplicate and retrospective
runs, late/pre-issuance rejection, source identity/datum mismatch, native
interval matching, insufficient samples, descriptive threshold counts and
explicit-event peak timing/magnitude behavior.

Production files, schedules, monitoring cohorts, notifications, subscribers,
Workers/D1, billing and deployment were not changed.
