# Issue #15 prospective forecast archive contract

Status: isolated research qualification; not a production collector or
schedule.

## Ownership and evidence boundary

This contract is FCST-003 on `research/issue-15-forecast-archive`, based on
`d5a55a59ab7872b186f785ace5118bce7c876465`. It consumes, but does not modify,
the FCST-001 archive/verification foundation and FCST-002 approval-gated
runner templates:

| Dependency | Exact checkpoint | Evidence |
| --- | --- | --- |
| FCST-001 | `478c914c070ac5619ce72ed41be3cdb62127b6d4` | `docs/forecast-verification/FCST-001-OWNER-REPORT.md` on `research/coastal-forecast-verification` |
| FCST-002 | `9cdb8837e952670be04d80053111deba7fab2b63` | `docs/forecast-verification/FCST-002-INFRASTRUCTURE-OWNER-REPORT.md` on `research/coastal-prospective-capture` |
| DATA-003 | `1e2e2d588d060c1097cbd69a0604f167ab1f4ec8` | `docs/research/une-data-acquisition/DATA-003-OWNER-REPORT.md` |
| GIS-004 | `bb0bf59ee67a88d5993dda7b3fc41fdea09beedf` | register result: Camp Ellis sensor-zero gate remains open |

FCST-001 reports two real current issued products but zero eligible pairs.
FCST-002 reports two issued runs, 139 observations and 278 candidates but zero
eligible pairs; its isolated runner is not provisioned or activated. Those are
scientific limits, not test fixtures to be promoted.

## Immutable record contract

Each forecast run must preserve `source`, `source_role`, `product_id`, `station_id`,
`variable`, `unit`, `datum`, `issued_at`, `fetched_at`, the complete native
`values[]` series, the exact raw response body, and its matching SHA-256. `source_role` must
be `operational_forecast`; synthetic forecasts and astronomical predictions are
rejected before archival. Times are aware UTC ISO-8601 values. A valid time before issuance is rejected. A duplicate raw
hash for the same source/product/issue is suppressed. A changed payload with
the same source/product/issue is appended as a revision with `revision_of`; it
never overwrites the earlier record.

Observations preserve station, variable, unit, datum, sensor timestamp, value
and source quality state. `approved` and `verified` are the only qualities
eligible for the deterministic event fixture; provisional observations remain
archived but do not silently enter the metric sample.

The package is deliberately side-effect free. It does not fetch NOAA, write a
schedule, publish data, or alter a Worker/D1 path. An approved collector may
call it only after preserving the original response bytes and source metadata.
Malformed archived records are ignored by selection rather than allowed to
crash verification. Selection re-applies issue-before-valid, fetched-after-issued
and revision-number gates. A supplied event peak must equal the deterministic
observed peak inside the declared event window, and fewer than two approved/verified observations return
`insufficient_sample` without producing lead metrics.

## Fixed-lead verification

For an event with an independently selected observed peak, the cutoff for lead
`L` is `observed_peak_at - L hours`. The selected forecast must have
`issued_at <= cutoff`, exact station/variable/unit/datum identity, and a valid
point in the predeclared event window. Among qualifying runs, the latest issue
time wins. The implementation tests 24, 12, 6 and 3 hours. A missing cutoff is
reported as `missing_forecast`; no synthetic forecast, later issue, hindsight
rewrite, or astronomical prediction fills it.

For each eligible row the deterministic outputs are signed height error,
absolute height error and timing error. Aggregate metrics are bias, MAE, RMSE,
mean timing error and sample count. With no eligible rows the metrics object is
empty rather than a zero-valued skill claim. Cross-datum Camp Ellis/Portland
matches are rejected until the GIS-004 datum gate is closed.

## Reproducible qualification

```text
python3 -m unittest -v tests.test_issue15_forecast_archive
python3 -m py_compile research/issue15_forecast_archive/forecast_archive.py
git diff --check
```

The focused suite has passing deterministic tests covering UTC and
issue/valid ordering, duplicate/revision behavior, raw-payload integrity,
no-look-ahead cutoff
selection, missing snapshots, identity/datum rejection and deterministic
metrics. These tests qualify the contract only; they do not qualify NOAA
coverage, an operational schedule, forecast skill, a Camp Ellis datum
conversion, or production use.

## Independent review required

Before integration, a fresh scientific reviewer must inspect the exact
candidate commit and verify the source/datum/eligibility claims against the
original FCST-001/002 evidence. A separate engineering reviewer must inspect
the exact code and test output for immutability, revision handling, cutoff
leakage, malformed-input behavior, and absence of production paths. FCST-001
and FCST-002 owners must separately confirm their branches were not modified.
No review or owner confirmation authorizes deployment or schedule activation.
