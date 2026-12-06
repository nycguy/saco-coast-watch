# SacoCast production data freshness and delivery reliability remediation

Date: 2026-12-06 UTC  
Repository: nycguy/saco-coast-watch  
Production URL: https://nycguy.github.io/saco-coast-watch/  
Incident evidence: scheduled Actions runs 47679272700, 47676568642, 47628544108, and 47625593974

## Executive result

The defect is a scheduler-delivery failure. The collectors that did run completed in roughly one to three minutes, published a consistent manifest, and passed data validation. GitHub's best-effort 'schedule' event was delivered only 15 times in the seven days reviewed for a workflow configured for 1,009 ten-minute slots. The independent health monitor was subject to the same failure domain.

The remediation keeps the existing authoritative acquisition code and GitHub Pages product. The already-deployed Cloudflare alert Worker now has two Cron Triggers that dispatch narrow GitHub 'repository_dispatch' events with bounded retries. GitHub schedules remain as a backup. Data publication remains one atomic 'data-delivery' branch commit, and the browser still falls back to the same-origin Pages snapshot and then local last-known-good data. A new 'ops-validation' branch stores a rolling validation log.

The Cloudflare dispatch path requires one owner-controlled secret and a Worker release; those external authorization steps could not be completed from this repository-only session. Until that step is complete, the production architecture remains the old GitHub-schedule path. This document does not claim the 72-hour validation has passed.

## Phase A — baseline and root cause

### Measured scheduled history

The GitHub Actions API was sampled through 2026-12-06T17:30Z. The interval statistics below are start-to-start intervals between runs whose event was 'schedule'; coverage is actual scheduled starts divided by cron slots in the stated window. Duration is the workflow metadata start-to-completion interval and queue delay is created-to-start.

| Workflow | Window | Expected slots | Actual scheduled starts | Coverage | Success / failure / cancelled | Median interval | P95 interval | Maximum interval | Median duration | P95 duration | Median queue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Refresh marine winds and deploy dashboard | 7 days | 1,009 | 15 | 1.5% | 15 / 0 / 0 | 534.6 min | 1,146.7 min | 1,526.3 min | 1.4 min | 2.7 min | 0 min |
| Capture coastal history | 7 days | 673 | 15 | 2.2% | 15 / 0 / 0 | 531.4 min | 1,150.6 min | 1,522.1 min | 0.9 min | 15.6 min | 0 min |
| Monitor SacoCast data delivery | 7 days | 673 | 15 | 2.2% | 2 / 13 / 0 | 519.4 min | 1,306.6 min | 1,380.6 min | 0.2 min | 0.3 min | 0 min |
| Refresh marine winds and deploy dashboard | 30 days | 4,321 | 96 | 2.2% | 91 / 5 / 0 | 433.1 min | 694.3 min | 1,526.3 min | 1.0 min | 3.1 min | 0 min |
| Capture coastal history | 30 days | 2,881 | 96 | 3.3% | 95 / 1 / 0 | 426.4 min | 715.8 min | 1,522.1 min | 0.7 min | 4.4 min | 0 min |
| Monitor SacoCast data delivery | 30 days | 2,881 | 20 | 0.7% | 6 / 14 / 0 | 515.2 min | 1,306.6 min | 1,380.6 min | 0.2 min | 0.3 min | 0 min |

These are repository-visible Actions execution counts, not account billing exports. The 30-day sample extends back to 2026-11-06; the API retained older runs but the 30-day window is the directly comparable incident period.

The named runs corroborate the incident:

- '47625593974': successful refresh, created 2026-12-06T08:00:11Z.
- '47628544108': health monitor failure, created 2026-12-06T08:33:56Z.
- '47676568642': successful refresh, created 2026-12-06T17:01:32Z; completed 2026-12-06T17:04:11Z.
- '47679272700': health monitor success, created 2026-12-06T17:27:58Z; completed 2026-12-06T17:28:12Z.

The gap between the two successful refresh starts is 541.35 minutes (about nine hours). The successful refresh's measured runtime is 159 seconds; the monitor's is 14 seconds. This rules out a normal collector duration or runner queue backlog as the primary explanation for that gap.

### Publication and source freshness at inspection

The current independent manifest was published at '2026-12-06T17:03:33Z', publication 'eaa0cf9e1cfab8a6'. At the 17:30Z inspection it was about 26.5 minutes old and within the 30-minute manifest limit. Dataset timestamps were:

- wind '17:01:48Z'; NDBC 44007 observation '16:40Z'; WEXM1 observation '16:00Z';
- coastal alerts '17:01:50Z';
- hazards '17:01:51Z';
- briefing/history '17:01:53Z';
- webcam preview '17:03:02Z';
- EastCast '17:03:09Z'.

The different source observation times are expected: NDBC reports on its own cadence and the collectors preserve the observation timestamp rather than equating retrieval with a new measurement. The live data path had no evidence of a malformed manifest, partial data-delivery commit, or upstream-wide outage.

### Delivery, caching, and fallback behavior

'data-delivery' publishes the manifest and eight datasets in one commit with SHA-256 hashes. 'js/data.js' rejects a missing, malformed, future-dated, stale, or schema-incompatible independent snapshot, requests the same-origin Pages snapshot with a cache-busting query, then uses in-session or browser last-known-good data. Fetches use 'cache: no-store'; no data cache is implemented in 'push-sw.js'. The Pages fallback does not carry the independent manifest, so the browser treats it as a fallback path and continues to show each source's own timestamp/freshness status.

Before this change, the fallback path was operationally safe but invisible. The dashboard now labels the active delivery mode as 'Independent snapshot active', 'Pages fallback active', or a last-known-good mode; source observation, issuance, forecast, and publication timestamps remain separate.

### Root-cause conclusion

| Candidate | Evidence | Finding |
| --- | --- | --- |
| GitHub schedule delivery | 15/1,009 refresh slots in seven days; multi-hour gaps; GitHub documents scheduled events can be delayed under load | Primary cause |
| Collector runtime | Successful runs generally 1–3 minutes; no sustained queue delay | Not primary |
| Concurrency | 'pages' is non-cancelling and serialized; it protects publication ordering but does not explain missing event creation | Safeguard, not cause |
| Publication logic | Atomic data-delivery commit, hash verification, and fallback worked on successful runs | Not primary |
| Upstream availability | Individual source timestamps and explicit source-health statuses were present | Contributing risk only, not incident cause |
| Browser caching/service worker | 'no-store', cache-busting fallback, no data cache in push service worker | Not primary |
| Monitoring | Health workflow shared the same unreliable GitHub scheduler and therefore missed its own checks | Secondary design defect |

## Phase B — alternatives and decision

Scores are 1 (poor) to 5 (strong). Weighted score is the sum of score × criterion weight / 5.

| Alternative | Reliability / freshness 30% | Zero cost 25% | Maintainability 15% | Recovery 15% | Security 10% | Migration 5% | Weighted score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Browser-direct acquisition only | 3 | 5 | 4 | 2 | 3 | 5 | 3.55 |
| GitHub schedule only, tuned cron offsets | 2 | 5 | 5 | 2 | 4 | 5 | 3.35 |
| New external scheduler service | 3 | 3 | 2 | 3 | 3 | 3 | 2.85 |
| Cloudflare Worker directly acquires and republishes all Python datasets | 4 | 3 | 2 | 4 | 3 | 1 | 3.10 |
| Cloudflare Queues/KV/D1/R2 data plane | 4 | 2 | 2 | 5 | 4 | 1 | 3.15 |
| **Existing pipeline + Cloudflare Cron dispatch + GitHub backup + browser fallback** | **5** | **4** | **4** | **4** | **4** | **4** | **4.20** |

The selected design is a hybrid because it removes the observed scheduler single point of failure without rewriting the acquisition code or moving authoritative data into a second storage system.

Current official limits checked 2026-12-06:

- Cloudflare Workers Free: 100,000 requests/day, 128 MB memory, 50 subrequests/request, 6 simultaneous outgoing connections, five Cron Triggers/account, and 10 ms CPU per Cron invocation. Cron Triggers execute in UTC. Sources: [Workers limits](https://developers.cloudflare.com/workers/platform/limits/) and [Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/).
- Workers KV Free adds 100,000 reads/day but only 1,000 writes/day and 1 GB storage; it is unnecessary for this dispatcher. Source: [KV limits](https://developers.cloudflare.com/kv/platform/limits/).
- Queues Free includes 10,000 operations/day with 24-hour retention; a queue is not needed for a single idempotent event dispatch. Source: [Queues pricing](https://developers.cloudflare.com/queues/platform/pricing/).
- D1 Free has enforced daily row-read/write and storage limits; adding operational telemetry there would couple health to the notification database. Source: [D1 FAQ](https://developers.cloudflare.com/d1/reference/faq/).
- R2 has free monthly included storage/operations and free egress, but introducing it would add a second public data origin and another account quota to verify. Source: [R2 pricing](https://developers.cloudflare.com/r2/pricing/).
- GitHub documents that 'schedule' events can be delayed during high load. Source: [GitHub scheduled workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows).

The Worker dispatcher makes 144 refresh dispatches/day and 96 history dispatches/day, uses no KV/D1/R2/Queues, and retries only transient dispatch failures twice after the initial attempt.

## Before and after

### Before

    GitHub schedule (best effort)
       ├── Refresh collector -> Pages artifact -> GitHub Pages
       ├── Atomic data-delivery branch publication
       └── Health monitor (same schedule failure domain)
    Browser -> independent raw data -> Pages snapshot -> local last-known-good

### After implementation

    Cloudflare Worker Cron (*/10 UTC) --bounded retry--> repository_dispatch:sacocast-refresh
          |                                             ├── existing collector -> Pages + data-delivery
          |                                             └── independent health + ops-validation record
    Cloudflare Worker Cron (*/15 UTC) --bounded retry--> repository_dispatch:sacocast-history
                                                          └── existing history capture -> coastal-history

    GitHub schedule remains a backup for refresh, history, and health.
    Browser -> independent manifest/hash-checked data
            -> Pages fallback with visible delivery-mode label
            -> session/browser last-known-good with source timestamps

No new acquisition source, notification service, or storage plane is introduced.

## Phase C — implemented controls

- Separate acquisition, validation, publication, history capture, Pages deployment, and health validation boundaries remain intact.
- The Worker dispatcher sends only event type and non-sensitive timing metadata; it never receives NOAA data and never logs the GitHub token.
- Dispatch retries are bounded (0, 1, and 3 seconds) and stop on non-rate-limited client errors.
- Existing Pages and history concurrency groups provide duplicate execution protection and preserve publication ordering.
- Publication remains one 'data-delivery' commit with a manifest and hashes; invalid inputs are rejected before publication.
- The browser refuses stale independent datasets, then uses Pages fallback and last-known-good data without fabricating values.
- Source-specific freshness limits are preserved in the manifest and source panels.
- 'ops-validation/operational-validation.json' records check intervals, publication intervals, manifest age, every dataset age, violations, and recovery events. It retains 30 days of samples and explicitly declares a 72-hour validation window.
- The source/fallback indicator is accessible, live, and intentionally compact. It states that source timestamps remain authoritative when fallback is active.

## Phase E — monitoring and recovery

The independent health workflow runs from both the Cloudflare-dispatched 'sacocast-refresh' event and the existing GitHub 15-minute schedule. It writes a sample even when the health gate fails, then fails the workflow for the owner-visible GitHub Actions signal. The workflow uses 'contents: write' only to update the dedicated 'ops-validation' branch; it does not modify 'main', 'data-delivery', history, or subscriber data.

Automatic recovery sequence:

1. Cloudflare Cron sends a repository event; dispatch retries are bounded.
2. The Pages/history workflows serialize duplicate events and publish only after validation.
3. A later Cloudflare or GitHub event retries a failed acquisition.
4. The health workflow records a stale or malformed-manifest violation, and GitHub's failed-workflow notifications are the owner notification path.
5. When a later check is healthy, the log records a recovery event and publication interval.

Owner notification is intentionally low-noise: enable GitHub Actions failure notifications for this public repository. No email, Resend, Web Push, paid telemetry, or duplicate alert channel was added. A persistent failure is a failed health workflow plus an 'ops-validation' record, not a fabricated coastal warning.

## Phase F — tests and verification

New deterministic coverage includes:

- nine-hour stale-manifest simulation;
- source-specific age limits;
- recovery and interval recording;
- invalid manifest fail-closed behavior;
- dispatcher mapping, missing-secret fail-closed behavior, transient retries, and no retry on authentication errors;
- workflow contract checks for dispatch triggers, separate Cron expressions, and persistent validation permissions.

The expected nine-hour response is 'stale', with a recorded manifest violation; no observation or forecast is synthesized. The full existing 'bash scripts/validate-local.sh' suite and the production workflow's exact artifact/live checks remain required after the owner enables the Worker path. A physical iPhone test remains an owner/device check; the Cloud desktop does not prove physical iPhone Safari behavior.

## Cost budget and safeguards

| Resource | Expected use | Guardrail |
| --- | --- | --- |
| GitHub Actions | Public standard Ubuntu runner; refresh every 10 min, history every 15 min, health every 10–15 min | No private mirror, paid/larger runner, or new fan-out |
| GitHub Pages | Existing static site and artifact | Existing deployment only |
| Cloudflare Worker | Existing Worker, two Cron Triggers, 240 invocations/day | Remain on Workers Free; no new Worker service |
| Cloudflare KV/D1/R2/Queues | None added for remediation | No new bindings or data |
| GitHub token | One fine-grained token limited to this repository's repository-dispatch capability | Store only as Worker secret; rotate/revoke through owner account |
| NOAA/NWS/NDBC/NHC | Existing public authoritative sources | Preserve rate limits, source attribution, and timestamps |

The zero-cost claim is conditional on the owner's Cloudflare account remaining on the Free plan and not enabling paid usage. The repository cannot inspect account-wide Cloudflare billing state. Configure an account spending limit or keep paid Workers disabled before release.

## Deployment and outstanding owner actions

Implementation commit and subsequent checkpoint SHA are recorded in PROJECT_STATE.json after verification. The production Worker release is intentionally not claimed from this session because its Cloudflare authorization is not available here.

Minimum owner action:

1. Create a fine-grained GitHub token for 'nycguy/saco-coast-watch' with only the permission required to dispatch repository events; do not use a broad personal token.
2. Add it to the repository as 'SACOCAST_GITHUB_SCHEDULER_TOKEN'.
3. Manually dispatch 'Release coastal alerts Worker' with 'apply_migrations_and_deploy=true'. The workflow copies the masked secret into the Worker and refuses an applied release if it is absent.
4. Verify '/health' reports the existing alert channels healthy and inspect the next 'sacocast-refresh' and 'sacocast-history' runs.
5. Leave the validation mechanism running for 72 actual hours. Do not mark it passed before 'ops-validation/operational-validation.json' contains 72 hours of evidence.

No owner action is needed for repository code, tests, docs, or the GitHub backup schedules. A Worker deployment is needed before the independent dispatcher is active.

## Status at document creation

- Root-cause analysis: complete from Actions API and live manifest evidence.
- Architecture implementation: committed with this document; Worker deployment pending required secret/authorization.
- Existing functionality/history/subscriptions/URLs: preserved by design; no D1 migration or subscriber mutation.
- Deterministic tests: added; exact-head CI and existing local suite must complete after commit.
- Live production verification: the current manifest and Pages production URLs were read; the changed production behavior cannot be declared verified until the Pages workflow and then the Worker release complete.
- 72-hour operational validation: not started; not passed.
