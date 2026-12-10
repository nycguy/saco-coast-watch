# Verification and release evidence

This file distinguishes implementation tests, deployment and later operational acceptance.

## Local validation

Pinned browser environment: Playwright 1.60.0, Pillow 11.3.0, bundled Chromium 148.0.7778.96 (build 1223), headless. Command: `SACOCAST_PYTHON=/tmp/saco-venv/bin/python bash scripts/validate-local.sh`.

Python deterministic suite: 184 passing tests including a real temporary bare-Git concurrent-push rejection and a validation-clock test that requires the live release marker. Node suite: 245 passing tests, including Worker, subscription/preferences, checksums, cached corruption, whole-publication recovery, overlapping readers, unavailable storage and pinned archive retrieval. Syntax and workflow YAML parsing passed. The artifact verifier includes the dynamic publication module.

The full local suite also exercises street/aerial/mobile maps, NOAA tide/OFS and briefing/modal fixtures, six responsive widths (320–1440), weather alerts, Camp Ellis forecast, EastCast and mocked push enrollment/persistence. Browser mocks generate matching manifests; production code never bypasses checksums. Additional fixture coverage exercises an embedded current still and the commit-pinned saved-image archive.

Pre-release testing exposed and corrected an external-classic-script import path, legacy briefing test schema, missing desktop fixture initialization, and the independent camera/history-asset dependencies. Earlier failing attempts are not counted as passing validation.

## Review

Reviewed actual code and workflow changes against integrity, privacy, cost, release and recovery criteria using the framework review skill. Counterexamples addressed: stale mutable discovery with newer payload; mixed cached bytes; publication supersession; rejected non-fast-forward update; rollback with unavailable browser storage; concurrent refresh/read activation; missing dynamic artifact module; fresh webcam timestamp with stale Pages JPEG; and retained validation history after request failure. Subscription data and Worker notification behavior are unchanged. No new third-party runtime package is introduced.

## Production and 72-hour acceptance

Deployment and live evidence will be appended after the release completes. The 72-hour result is pending until at least 72 real hours after the live release marker is observed. Inspect [the persistent validation branch](https://github.com/nycguy/saco-coast-watch/blob/ops-validation/operational-validation.json), particularly `assessment`, `workflow_metrics`, and raw entries; inspect the health workflow for integrity or service failures. Healthy delivery slots alone do not establish successful refresh opportunities or external-source health. Missing/cancelled/failed executions remain visible.

## Modified paths

- `.github/workflows/data-delivery-health.yml`
- `.github/workflows/update-wind-and-publish.yml`
- `docs/reliability/REMEDIATION.md`
- `docs/reliability/VERIFICATION.md`
- `docs/reliability/baseline-2026-12-10.json`
- `docs/reliability/failure-classification.json`
- `docs/reliability/workflow-baseline-runs.json`
- `eastcast/app.mjs`
- `eastcast/index.html`
- `index.html`
- `js/app.js`
- `js/data.js`
- `js/hazards.js`
- `js/map.js`
- `js/publication.mjs`
- `js/webcams.js`
- `scripts/build_data_manifest.py`
- `scripts/build_validation_artifact.py`
- `scripts/check_data_delivery_health.py`
- `scripts/fetch_webcam_snapshots.py`
- `scripts/production_health.py`
- `scripts/publication_guard.py`
- `scripts/record_operational_validation.py`
- `scripts/refresh_due.py`
- `scripts/reliability_metrics.py`
- `scripts/verify_data_delivery.py`
- `scripts/verify_site_artifact.py`
- `scripts/workflow_metrics.py`
- `tests/camp_ellis_forecast_smoke.py`
- `tests/eastcast_smoke.py`
- `tests/publication.test.mjs`
- `tests/publication_fixtures.py`
- `tests/test_data_delivery_contract.py`
- `tests/test_fetch_webcam_snapshots.py`
- `tests/test_publication_reliability.py`
- `tests/test_reliability_workflow_contract.py`
- `tests/test_verify_data_delivery.py`
- `tests/test_verify_site_artifact.py`
- `tests/test_workflow_contract.py`
- `tests/tide_outlook_smoke.py`
