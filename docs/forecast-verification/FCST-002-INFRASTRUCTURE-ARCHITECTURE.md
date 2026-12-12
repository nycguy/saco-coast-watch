# FCST-002 infrastructure architecture and qualification

Date: 2026-12-12 UTC  
Status: pre-provision implementation complete; provisioning and recurring activation not authorized  
Branch baseline: `3231f7b4d417a2e8df4355511a5ab9669c3759a1`

## Decision

Use a dedicated private GitHub research repository as the durable private
source/state/artifact layer, with one separately isolated Cloudflare Worker as
the primary six-hour dispatcher. Keep the private repository's native
`schedule` trigger in the template as a manual/recovery option, not as a
second concurrently active scheduler. The current public repository remains a
manual-only research checkout.

The Worker has no data bindings. It sends one `repository_dispatch` event with
the deterministic UTC slot. The private workflow serializes all triggers,
deduplicates schedule/dispatch/manual recovery by slot ID, runs the existing
collector, creates a <=1 MiB compact bundle, records checksums and health, and
commits only private ledger/health state. Raw source bytes remain in the
authorized private Drive handoff. This is the simplest design that addresses
the measured branch-registration limitation without modifying `main`, the
production Worker/D1 or the operational acceptance monitor.

No repository, Worker, secret, Cron Trigger or recurring runner was created.
The directive requires explicit owner approval of the specific repository and
architecture before provisioning, then a separate explicit recurring
activation approval after dry-run evidence.

## Alternatives

| Option | Qualification | Reason |
| --- | --- | --- |
| Public research branch in `saco-coast-watch` | Reject | The workflow is absent from the default branch's registered Actions list; dispatch returned 404. The repository is public. |
| Private repository with native GitHub schedule as sole runner | Reject as sole scheduler | It solves private persistence but GitHub schedule history in the current account has material missed/failure/cancellation gaps; native schedules are best-effort. |
| Existing `saco-coastal-alerts` Worker/D1 | Reject | It is production infrastructure with two cron schedules and live subscriber/notification state. |
| Dedicated private repository plus one isolated Worker dispatcher | Recommend, approval-gated | Separates source/artifacts and scheduling from production; provides deterministic recovery and no research storage binding in Cloudflare. |
| Local/ephemeral/third-party runner | Reject | No durable unattended private state within the verified zero-cost boundary. |

Only one scheduler may be active for the normal cadence. Enabling both the
Worker and native schedule concurrently would create duplicate runner-minute
consumption; idempotency protects data correctness but not account quota.

## Actual account and resource evidence

### GitHub

The authenticated account can administer `nycguy/saco-coast-watch`, but the
repository is public and defaults to `main`. The registered Actions list has
six workflows and no FCST-002 workflow; the workflow lookup returns HTTP 404.
The repository has zero current Actions artifacts. Eight private repositories
are visible, but none is a dedicated FCST-002 repository.

Account-level plan, private Actions minutes, artifact allowance/usage,
retention settings, variables and secrets could not be read: the account
response exposes null plan fields and the repository Actions settings,
variables and secrets endpoints return HTTP 403 or 404 to the available
integration. These are not inferred as zero. Owner action is required to
capture the GitHub billing/Actions settings readback before provisioning.

Existing project evidence measured scheduled-workflow coverage at 1.5% over
seven days and 2.2% over 30 days, with a 534.6-minute median refresh interval
over seven days. This is why a native schedule is not accepted as the sole
reliability mechanism.

### Cloudflare

The existing `saco-coastal-alerts` health endpoint was read-only verified
healthy during this checkpoint. Its configuration has production D1 binding
`saco-coastal-alerts` and two cron schedules, `*/10 * * * *` and `*/15 * * * *`.
The selected environment has no Cloudflare credential variables, no Wrangler
client and no outbound identity. No research Worker or research storage
binding is present in the repository.

The account's actual plan, current consumption, available Cron Trigger slots,
CPU/request headroom, billing setting and enforceable no-cost control could
not be verified. Owner action is required to capture those values. Published
free-tier figures in existing project documentation remain planning values,
not account measurements.

The machine-readable readback is in
`FCST-002-INFRASTRUCTURE-EVIDENCE.json`.

## Resource budget

| Resource | Planned bound | Qualification |
| --- | ---: | --- |
| UTC collection opportunities | 4/day; 360/90 days | Required cadence |
| Active primary workflow jobs | <=360/90 days | One scheduler active; duplicates skip before collector |
| Worker Cron invocations | <=360/90 days | One `0 */6 * * *` trigger |
| Dispatcher HTTP attempts | <=720/90 days | One retry per slot, no infinite retry |
| Workflow wall-time cap | 5 minutes/job | Includes setup, tests, collection, bundle and state commit |
| Planning runner-minute use | <=1,800 minutes/90 days | 360 x 5 minutes; only a planning calculation until account quota is read |
| Compact private bundle | <=1 MiB/run | Hard rejected by `fcst002_bundle.py` |
| 90-day rolling artifact budget | <=360 MiB | 360 x 1 MiB worst case |
| Rolling stop threshold | 400 MiB | Stop before shared/private quota exhaustion |
| Collector runtime | 120 seconds/run | Existing collector hard cap |
| Source attempts | 8/run; one retry/request | Existing collector hard cap |
| Normalized archive | 500 runs / 25 MiB | Existing collector hard cap |
| Cloudflare storage | 0 research bindings | No KV, R2, D1 or Queues |
| Recurring cost | $0 | Billing lock and actual free eligibility still required |

If native schedule and Worker dispatcher are both active, the worst-case
duplicate runner budget is 720 jobs / 3,600 planning minutes and exceeds the
published 2,000-minute planning value. That configuration is prohibited unless
the owner verifies materially greater account headroom and approves a revised
budget.

## Security and isolation

- The private workflow uses repository-scoped `contents: write` only for its
  own state ledger; it stores no production secrets or subscriber data.
- The Worker has no D1/KV/R2/Queues bindings. Its only secret is a narrowly
  scoped GitHub dispatch credential, added after approval and never logged.
- All source requests remain HTTPS-only and use existing response/request
  limits. Malformed, oversized, stale, checksum-invalid or incomplete data is
  recorded as unavailable/degraded, never synthesized.
- Artifact names, logs and public evidence contain no private Drive IDs,
  signed URLs, credentials or restricted UNE rows.
- The state ledger is atomic and serialized. Duplicate schedule, dispatch and
  manual events share the same deterministic slot ID. A workflow success is
  recorded separately from actual scientific capture and eligible-pair count.

## Activation, recovery and deactivation

1. Owner supplies actual GitHub/Cloudflare quota and billing readbacks, exact
   private repository/access list, secret scope and approval to provision.
2. Provision the private repository from the bootstrap instructions, push the
   template to its default `main`, and independently verify private visibility,
   workflow registration and least-privilege access.
3. Run fixture failure/recovery tests, one actual capture and independent
   private artifact retrieval. Confirm bundle checksum, ledger, health and no
   private-reference leakage.
4. Provision the isolated Worker only after the separate architecture approval;
   test one dispatch with its Cron Trigger disabled.
5. Obtain explicit recurring activation approval, enable exactly one primary
   scheduler, and observe four expected opportunities/24 hours. Record missing
   slots rather than manufacturing healthy windows.
6. On failure or quota pressure, disable the scheduler, preserve the last
   verified ledger/bundle, revoke the dispatch credential if necessary, and
   use manual recovery for specific missing slot IDs. Do not retry indefinitely.
7. To deactivate, disable the private workflow/Worker trigger, revoke the
   scoped token, preserve private research records according to the retention
   decision, and leave all production resources unchanged.
