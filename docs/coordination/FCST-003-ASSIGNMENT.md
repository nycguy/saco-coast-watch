# FCST-003: Issue #15 prospective archive integration and verification contract

## Objective
Build the isolated, nonproduction integration contract for issue #15 using the already-qualified FCST-001 archive/verification foundation and FCST-002 runner templates. Add immutable archive semantics, fixed-lead no-look-ahead matching, deterministic metrics and regression tests that are safe to review and later integrate. This is not production activation.

## Baseline and ownership
- Baseline: d5a55a59ab7872b186f785ace5118bce7c876465 (main, verified 2026-12-28).
- Branch: research/issue-15-forecast-archive.
- Allowed paths: research/issue15_forecast_archive/**, tests/test_issue15_forecast_archive.py, docs/forecast-verification/ISSUE-15-ARCHIVE-CONTRACT.md, docs/forecast-verification/ISSUE-15-RESUME.md.
- FCST-001 branch research/coastal-forecast-verification and FCST-002 branch research/coastal-prospective-capture remain untouched and authoritative for their existing code, private artifacts and runner templates.

## Dependencies
Consumes FCST-001 (478c914c070ac5619ce72ed41be3cdb62127b6d4), FCST-002 (9cdb8837e952670be04d80053111deba7fab2b63), DATA-003 (1e2e2d588d060c1097cbd69a0604f167ab1f4ec8) and GIS-004 Camp Ellis datum gate. No production integration, schedule, Worker/D1, subscriber, notification, billing or release work is permitted.

## Acceptance
The package must prove: UTC normalization; immutable raw-payload identity and revisions; duplicate suppression; issue-before-valid validation; latest forecast available at 24/12/6/3-hour cutoffs; no-look-ahead leakage; exact station/variable/unit/datum compatibility; missing and insufficient-sample states; deterministic signed/absolute error, timing error, bias, MAE and RMSE; and explicit exclusion of synthetic forecasts, astronomical predictions and unresolved Camp Ellis cross-datum pairs.

## Review and handoff
Run focused deterministic tests and git diff --check. Publish exact candidate SHA, commands, results, limitations and independent scientific/engineering review requirements. The package remains research-only until FCST-001/002 owners, a fresh independent scientific reviewer and an independent engineering reviewer accept the exact artifact.

