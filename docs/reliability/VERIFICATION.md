# Verification and release evidence

This file distinguishes implementation tests, deployment and later operational acceptance.

## Local validation

Pinned browser environment: Playwright 1.60.0, Pillow 11.3.0, bundled Chromium 148.0.7778.96 (build 1223), headless. Command: `SACOCAST_PYTHON=/tmp/saco-venv/bin/python bash scripts/validate-local.sh`.

Python deterministic suite: 194 passing tests including a real temporary bare-Git concurrent-push rejection and a validation-clock test that requires the live release marker. Node suite: 248 passing tests, including Worker, subscription/preferences, checksums, cached corruption, whole-publication recovery, overlapping readers, unavailable storage and pinned archive retrieval. Syntax and workflow YAML parsing passed. The artifact verifier includes the dynamic publication module.

The full local suite also exercises street/aerial/mobile maps, NOAA tide/OFS and briefing/modal fixtures, six responsive widths (320–1440), weather alerts, Camp Ellis forecast, EastCast and mocked push enrollment/persistence. Browser mocks generate matching manifests; production code never bypasses checksums. Additional fixture coverage exercises an embedded current still and the commit-pinned saved-image archive.

Pre-release testing exposed and corrected an external-classic-script import path, legacy briefing test schema, missing desktop fixture initialization, and the independent camera/history-asset dependencies. Earlier failing attempts are not counted as passing validation.

## Review

Reviewed actual code and workflow changes against integrity, privacy, cost, release and recovery criteria using the framework review skill. Counterexamples addressed: stale mutable discovery with newer payload; mixed cached bytes; publication supersession; rejected non-fast-forward update; rollback with unavailable browser storage; concurrent refresh/read activation; missing dynamic artifact module; fresh webcam timestamp with stale Pages JPEG; and retained validation history after request failure. Subscription data and Worker notification behavior are unchanged. No new third-party runtime package is introduced.

## Production and 72-hour acceptance

First release attempt [48448187205](https://github.com/nycguy/saco-coast-watch/actions/runs/48448187205) published immutable revision `c03f75d631b5fc18a3ba3301057937205ff738c2`, publication `84a293da6e98e05b`, and passed its full data/archival integrity verification. It correctly stopped before Pages at a malformed responsive-test archive fixture (missing schema_version). The fixture was corrected to the actual index contract rather than weakening validation. The prior production application remained deployed, and independent data remained healthy. This failed release is retained as operational evidence.

Public cache headers captured 2026-12-10 01:27:15 UTC: both branch manifest and discovery pointer advertise `Cache-Control: max-age=300`; the pointer was a CDN HIT, `source-age: 26`. This directly demonstrates why repeated checks over about 60 seconds cannot require all independently cached mutable objects to reach one revision. The new design uses that mutable cache only for discovery.

Final deployment and live evidence will be appended after the corrected release completes. The 72-hour result is pending until at least 72 real hours after the live release marker is observed. Inspect [the persistent validation branch](https://github.com/nycguy/saco-coast-watch/blob/ops-validation/operational-validation.json), particularly `assessment`, `workflow_metrics`, and raw entries; inspect the health workflow for integrity or service failures. Healthy delivery slots alone do not establish successful refresh opportunities or external-source health. Missing/cancelled/failed executions remain visible.

## Modified paths

- `.github/workflows/data-delivery-health.yml`
- `.github/workflows/update-wind-and-publish.yml`
- `PROJECT_STATE.json`
- `docs/reliability/OWNER_REPORT.md`
- `docs/reliability/REMEDIATION.md`
- `docs/reliability/VERIFICATION.md`
- `docs/reliability/baseline-2026-12-10.json`
- `docs/reliability/bounded-fetch-action-result.json`
- `docs/reliability/failure-classification.json`
- `docs/reliability/live-data-assets.json`
- `docs/reliability/live-pages-fallback.json`
- `docs/reliability/live-production-verification.json`
- `docs/reliability/ops-policy-action-result.json`
- `docs/reliability/post-deployment-job-evidence.json`
- `docs/reliability/post-deployment-summary.json`
- `docs/reliability/release-action-result.json`
- `docs/reliability/slot-correction-action-result.json`
- `docs/reliability/upstream-cadence.json`
- `docs/reliability/validation-checkpoint.json`
- `docs/reliability/validation-slot-correction-evidence.json`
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
- `tests/responsive_accessibility_smoke.py`
- `tests/test_data_delivery_contract.py`
- `tests/test_fetch_webcam_snapshots.py`
- `tests/test_publication_reliability.py`
- `tests/test_reliability_workflow_contract.py`
- `tests/test_verify_data_delivery.py`
- `tests/test_verify_site_artifact.py`
- `tests/test_workflow_contract.py`
- `tests/tide_outlook_smoke.py`


Automatic run [48448980159](https://github.com/nycguy/saco-coast-watch/actions/runs/48448980159) completed successfully with the publish/Pages job skipped: a five-minute-old verified publication satisfied the deduplication gate. History run [48448913799](https://github.com/nycguy/saco-coast-watch/actions/runs/48448913799) succeeded independently.

Monitor [48448980248](https://github.com/nycguy/saco-coast-watch/actions/runs/48448980248) verified all data but failed its new Worker service probe. Investigation reproduced Cloudflare HTTP 403/error 1010 for Python's generic user-agent and HTTP 200 for the identified `SacoCast-Operations/1.0` client. The probe now uses that explicit identity and retains HTTP rejection codes; tests verify success and fail-closed rejection. No Cloudflare security setting or health gate was disabled. That sample also honestly recorded upstream NWS surf HTTP 500 and a 90.8-minute-old WEXM1 observation as external source limitations, separate from healthy SacoCast delivery.


Data-only experiment [48450730076](https://github.com/nycguy/saco-coast-watch/actions/runs/48450730076) exposed the remaining cached raw-pointer publication barrier. It did not deploy Pages and did not corrupt data: immutable verification succeeded, but exact mutable discovery remained stale. The final correction replaces that barrier with authoritative GitHub branch-reference discovery, retains the raw pointer as a browser fallback, bounds API polling, and reuses unchanged complete bundles. This failure remains in the rollout evidence and prior cohort; the final 72-hour window starts only when the revised release marker is live. Tests now directly forbid mutable fetches in authoritative verification and cover stale pointers, shared-IP API quota fallback and unchanged-bundle reuse.


Final authoritative-discovery application release [48452060889](https://github.com/nycguy/saco-coast-watch/actions/runs/48452060889), head `147799066385f340fd19b803fe0a68647a476455`, passed all hosted checks, Pages deployment and live verification. Full routine data-only run [48453442960](https://github.com/nycguy/saco-coast-watch/actions/runs/48453442960) then passed actual NOAA/NWS acquisition, publication and both immutable/authoritative verification, publication `2beadd9d24c532a0`; every Pages stage was skipped. It consumed 14 seconds in dedup/classification and 41 seconds in publication (55 total runner-seconds), versus a pre-change successful automatic-run median of 89 seconds. This single sample is 38% lower; it is not a steady-state savings claim. The seven-day all-outcome median was 111 seconds, including the false-failure retry loops.

A final operational-record check found that skipped Pages steps still produced `github-pages` environment records because the entire job declared that environment. The workflow now selects `coastal-data` for data-only execution and determines application release eligibility from actual changed payload paths. Workflow/scripts/tests-only pushes still validate and publish data without rebuilding Pages deployment records. Application payload changes, explicit manual releases, and unknown diffs retain the application deployment path.


Resume checkpoint, 2026-12-10 23:10 UTC observations: the operational-only push [48453930446](https://github.com/nycguy/saco-coast-watch/actions/runs/48453930446) passed and skipped every Pages stage, using `coastal-data`. All 132 completed refresh workflows since the final cohort began succeeded (129 repository-dispatch, two native schedule, one operational push). The 131 routine requests included 125 full acquisitions/publications and six deduplicated requests. Inspection of every job found zero executed routine Pages deployments. Median full routine elapsed time was 79 seconds versus the seven-day baseline successful-routine median of 89 seconds (11.2% lower); median summed runner time was 70 seconds. The earlier 55-second example remains documented as a single sample, not the sustained result.

All final-cohort integrity/freshness/service samples were healthy. The observed longest interval between publications was 18.52 minutes, within the 30-minute delivery limit. A reporting regression falsely reported 23 missing slots because it anchored buckets to the first sample's second. UTC cron alignment on the identical stored timestamps gives 127/127 eligible scheduled windows, with three initial-partial-window samples preserved separately. New deterministic tests cover jitter, genuine missing/failed windows, initial partial windows and cancelled workflow outcomes. The cohort clock remains 2026-12-10 02:00:52 UTC. At 21.16 hours this is still collecting, not a 72-hour pass.


Final resource-only run [48673244459](https://github.com/nycguy/saco-coast-watch/actions/runs/48673244459) passed real source acquisition, publication, authoritative integrity checks and all code/browser validation using depth-one Git reads. Pages registration/deployment/live-deploy stages were skipped. Accounting run [48671670239](https://github.com/nycguy/saco-coast-watch/actions/runs/48671670239) and corrected health [48671773861](https://github.com/nycguy/saco-coast-watch/actions/runs/48671773861) also passed. Isolated browser fault injection against the public production site blocked both discovery routes and verified the actual Pages fallback's eight checksums; its older publication was explicitly labelled pages-fallback rather than a fresh independent publication. This injection affected only the test browser and sent no notification.
