# FCST-002 execution-environment decision package

Date: 2026-12-12  
Scope: read-only qualification of an isolated, persistent, zero-cost research execution environment. The tested manual collector is reused; this package does not rebuild it, provision infrastructure, or activate recurring execution.

## Decision

Do not activate a recurring runner yet. The recommended approval-gated design is:

1. a dedicated private GitHub research repository, with the tested collector and private GitHub Actions artifact storage;
2. one separate Cloudflare Worker, isolated from `saco-coastal-alerts`, with one six-hour Cron Trigger that dispatches the private repository workflow; and
3. a native GitHub schedule retained only as a backup and manual/recovery path.

This is the smallest design that can provide private durable research storage and an independent scheduler without modifying production. A private repository by itself is acceptable for storage and backup execution, but its native schedule is best-effort and is not sufficient as the sole six-hour scheduler. The existing production Worker and D1 are rejected for isolation.

Nothing in this package creates the private repository, Worker, secret, schedule, or recurring runner. Those actions require owner approval after the account-specific quota and billing checks below.

## Qualified alternatives

| Option | Result | Reason |
| --- | --- | --- |
| Current public repository, branch-only workflow | Reject | Repository is public; the FCST-002 workflow is not registered and the Actions API returns 404. |
| Dedicated private repository with native GitHub schedule | Conditional | Gives private source/artifacts and simple operations, but schedule reliability is best-effort; use as backup, not sole scheduler. |
| Existing `saco-coastal-alerts` Worker/D1 | Reject | It is production infrastructure with existing cron triggers and state. Reusing it violates isolation. |
| New isolated Cloudflare Worker plus dedicated private repository | Recommend, approval-gated | Independent six-hour dispatch, private artifact storage, and no production mutation. Requires account-specific quota/billing verification. |
| Local, third-party, or ephemeral cloud runner | Reject | No durable private storage and/or no reliable unattended execution within the requested zero-cost boundary. |

## Evidence collected

### GitHub

- `nycguy/saco-coast-watch` is public, defaults to `main`, and the current authenticated principal has repository admin permission.
- Six workflows are registered. `actions/workflows/fcst-002-research-capture.yml` returns GitHub API `404 Not Found`, confirming the branch-only registration limitation remains unresolved in this repository.
- The repository currently has zero Actions artifacts.
- Eight unrelated private repositories are visible to the owner; no dedicated FCST-002 private repository exists.
- Actions settings, retention, variables, and secrets endpoints were not readable with the available integration token. The account plan and actual private Actions quota therefore remain unverified.
- Existing repository evidence records material schedule gaps, failures, and cancellations. GitHub native schedules are therefore treated as best-effort.
- Published planning values of 2,000 private Actions minutes/month and 500 MiB private artifact storage are planning assumptions only, not account measurements.

### Cloudflare

- The read-only health endpoint for `saco-coastal-alerts` was healthy at inspection time. Its configuration includes the production D1 binding and two existing cron schedules: `*/10 * * * *` and `*/15 * * * *`.
- No research Worker or research storage binding was found in the repository. The selected execution environment has no Cloudflare credentials, so account plan, quota headroom, billing lock, and trigger availability could not be verified.
- Published planning values are 100,000 requests/day, 10 ms CPU/invocation, 128 MiB memory, five Cron Triggers/account, 50 subrequests/request, and six simultaneous outgoing connections. These are not account measurements.

The detailed machine-readable evidence is in [FCST-002-EXECUTION-ENVIRONMENT-EVIDENCE.json](FCST-002-EXECUTION-ENVIRONMENT-EVIDENCE.json).

## Resource budget and stop conditions

| Resource | Bound |
| --- | ---: |
| Collection cadence | 4 runs/day, 360 runs/90 days |
| Dispatch attempts | 1 dispatch plus 1 retry/run, 720 attempts/90 days |
| Isolated Worker invocations | 360/90 days |
| Collector network attempts | 8 maximum/run, 2,880/90 days |
| Private artifact bundle | 1 MiB hard cap/run |
| Planned 90-day artifact budget | 360 MiB (377,487,360 bytes) |
| Stop threshold | 400 MiB rolling total; stop before exceeding it |
| Planning-quota headroom | 100 MiB minimum against the 500 MiB planning value |
| Per-run duration | 120 seconds hard limit |
| Retention | 90-day rolling window |
| Cloudflare state/storage | No KV, R2, D1, Queues, or other research binding |
| Recurring cost | $0 target; billing lock must be verified before activation |

The actual FCST-002 capture bundle was 33,725 bytes with SHA-256 `d72d824958a969a8eaff2dc676c1c2183e528e1524106d2c0cb20311c31e6880`, well below the proposed cap. The collector must preserve issuance timestamps, valid intervals, source provenance, geographic applicability, units, vertical references, raw response checksums, and compatible-observation linkage. A full or failed upload, checksum mismatch, timeout, repeated dispatch failure, quota threshold, or missing provenance must stop that run and raise a durable failure record; it must not expand scope or retry indefinitely.

## Tested implementation plan (approval-gated; not executed)

1. Owner verifies the actual private GitHub Actions minutes/artifact quota, confirms private repository access, selects the repository name/owners, and confirms the $0 billing boundary.
2. Owner verifies the existing Cloudflare account is on an eligible free plan, has headroom for one research Cron Trigger, and has a billing lock or equivalent hard cost control.
3. Create the dedicated private repository with default branch `main`; import the exact tested collector and its verification tests. Grant only repository-scoped workflow permissions and store no production credentials.
4. Add a workflow accepting `repository_dispatch` and manual dispatch, with a native six-hour schedule as backup. Use least-privilege contents read and repository-scoped artifact permissions. Apply the 120-second run bound, eight-attempt network bound, 1 MiB bundle cap, checksum verification, 90-day retention, and stop conditions.
5. After separate approval, create one isolated Worker with only `0 */6 * * *`, a narrowly scoped GitHub dispatch credential, no production bindings, and no research data storage. Test dispatch, duplicate delivery, timeout, credential failure, checksum failure, quota threshold, and recovery without enabling the recurring trigger.
6. Perform a signed-off dry run and 24-hour observation. Activate the six-hour trigger only after the owner accepts the evidence and confirms the cost/isolation gates. Reconcile the 90-day rolling artifact total on every run.

## Acceptance state

The environment investigation and decision package are complete. The FCST-002 acceptance state remains partial because the owner has not approved a specific environment and no recurring runner may be activated before that approval. Production schedules, `main`, deployed applications, subscribers, notifications, and existing operational acceptance monitoring were not modified.
