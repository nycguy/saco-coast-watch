# SacoCast production reliability remediation — 2026-12-10

Status: production remediation deployed and verified; persistent 72-hour acceptance remains collecting. See OWNER_REPORT.md for the latest quantitative checkpoint.

## Acceptance and release boundaries

Preserve Pages URL, NOAA/NWS sources, all eight feeds, durable coastal-history branch, Worker scheduling, subscriptions and sound preferences. No subscriber test notifications, D1 changes, paid API, new hosting or paid runner. Require checksummed whole-publication activation, non-regressing publication, independent routine refresh and honest persistent monitoring. Framework main was inspected at `4d4b7f0b022bd57490c76cf6db98484486ec91d0`; v1.0.0 resolves to `50e35ece6acbe0fd640d250a6dd18691b263b03f`. Application HEAD before changes: `5363e1df` (checkpoint-only change after `720634af`). Applicable recovery and review instructions were read; this assignment explicitly authorizes production work beyond the framework pilot's earlier assessment restriction.

## Quantitative baseline

Evidence cutoff: 2026-12-10 01:00 UTC. Daily API partitions avoid GitHub's 1,000-result search ceiling. `workflow-baseline-runs.json` retains run IDs, SHAs, timestamps, events and outcomes; `baseline-2026-12-10.json` contains aggregates. Thirty days were queried, including days before a workflow existed. Never infer absent samples were healthy.

| Seven-day workflow | Runs | Success | Failure | Cancelled | Pending at extraction |
|---|---:|---:|---:|---:|---:|
| Refresh + Pages | 486 | 308 | 162 | 16 | 0 |
| Delivery monitor | 475 | 454 | 20 | 0 | 1 |
| Durable history | 321 | 292 | 0 | 29 | 0 |
| Worker release | 2 | 2 | 0 | 0 | 0 |

Refresh failure rate: 33.33%; successful runs / all runs: 63.37%. Expected ten-minute opportunities over seven days: 1,008; 474 refresh runs were schedule/dispatch and 12 were pushes. Run counts are **not** distinct-slot coverage. History expected 672 quarter-hour opportunities, with 320 schedule/dispatch runs. This window includes the earlier severe GitHub scheduling gap and the December 6 Cloudflare scheduling rollout; it must not be presented as steady-state Cloudflare coverage. Median refresh interval was 10 minutes, longest 877.57 minutes; median run elapsed duration was 111 seconds. Only 16 GitHub schedule events fired, while Cloudflare dispatched 458 refreshes. Thirty-day refresh totals: 591 runs, 396 success, 179 failure, 16 cancelled, median interval 10 minutes, maximum 1,526.27 minutes. Monitor totals: 489 runs, 459 success, 29 failure, one pending. See JSON for all workflow aggregates.

Seven-day failed-job inspection found 155 refresh failures at final independent delivery verification, two Python-test failures, two front-end test failures, two browser failures and one configure-Pages failure. Monitor had 13 enforcement-step failures and seven integrity-step failures. These are step classifications; earlier test failures are not silently classified as CDN faults. See `failure-classification.json` for every failed run.

## Confirmed causes and impact

1. Publication is atomic in Git, but retrieval from independently cached **mutable** manifest and dataset URLs is not atomic. Run 48440358041 verified eight immutable datasets, then received coastal-alerts hash `a429a602...f1b4e` where its mutable manifest expected `732f8fd1...f625`. This is direct evidence of incompatible cached publication components, not proof of a corrupt immutable commit.
2. The verifier required exact mutable-manifest equality within twelve five-second attempts. Run 48443291742 verified immutable publication `ba79fa5825818a13` but kept observing `96c90c4556d9d34f` at discovery. Pages and data push had succeeded. The comparison also wrongly rejected a valid newer publication. Extending that timeout alone cannot guarantee consistent reads.
3. Browser loaders used mutable payload URLs and checked schema/freshness but **not SHA-256**. Separate per-dataset fallback keys could mix revisions. EastCast had a separate weaker loader. This was a genuine integrity boundary defect even when monitoring was green.
4. Every ten-minute refresh configured, uploaded and deployed Pages although JS already supported an independent data origin. Pages completion preceded data activation; a deployment failure could prevent otherwise valid data delivery.
5. Monitoring validated whichever cached publication was visible, within 30 minutes, rather than the refresh's target. A green monitor and red exact-revision refresh can legitimately coexist. It did not demonstrate that the newly published revision reached users. Worse, validation-request exceptions could replace retained records with one error entry.
6. GitHub schedules alone remain demonstrably unreliable in this repository. Cloudflare dispatch is the working primary; native GitHub schedules remain an independent backup. GitHub concurrency permits one running/one pending job and can replace pending requests: cancellations are retained in metrics, not excluded.

Representative evidence: [failed 48443291742](https://github.com/nycguy/saco-coast-watch/actions/runs/48443291742), [checksum failure 48440358041](https://github.com/nycguy/saco-coast-watch/actions/runs/48440358041), [failed 48437331111](https://github.com/nycguy/saco-coast-watch/actions/runs/48437331111), [success 48441840515](https://github.com/nycguy/saco-coast-watch/actions/runs/48441840515). Logs were read independently; the reported preliminary diagnosis was not assumed.

Baseline durable store: 465 retained samples from December 6 20:30:49Z to December 10 00:50:50Z, 452 healthy and 13 stale. These old samples did not themselves check hashes. Git history independently contained 464 data-publication commits in the seven-day window, median interval 9.97 minutes, longest interval 877.8 minutes. Thus Actions failure count substantially overstates immutable-publication failure; neither it nor the old green monitor alone establishes user-facing integrity. Existing open PR #4 is an earlier incident-documentation checkpoint; it was inspected and left intact rather than overwriting its state.

## Publication and retrieval

Before: mutable manifest -> separately mutable datasets -> per-file fallback, no browser hash checks.
After: authoritative GitHub branch reference (cached in the browser for four minutes) -> immutable head-commit manifest -> eight immutable commit datasets; raw lightweight pointer is an independent discovery fallback -> SHA-256 and schema validation -> whole-bundle activation. Only discovery is mutable. Its cache age may lag; it cannot select payloads from multiple revisions. Integrity does not rely on a cache-busting header. The data-only production experiment disproved unique-query cache busting: raw discovery still returned the prior publication for the full verification window. The verifier now reads the authenticated authoritative GitHub reference, then validates immutable content at that head. It never requires mutable raw objects to converge. A newer valid head is accepted; an older or incomplete one is rejected. The bounded verification window is unchanged.

```mermaid
sequenceDiagram
  participant R as Serialized refresh
  participant G as Git data-delivery
  participant B as Browser
  participant A as GitHub ref API
  R->>R: Acquire sources, assemble, validate eight feeds
  R->>G: Create immutable snapshot commit S
  R->>G: Child commit P contains publication.json revision=S
  R->>G: Non-force push P (snapshot and pointer atomically reachable)
  B->>A: Read data-delivery branch ref (at most 15/hour/client)
  A-->>B: Immutable head P
  B->>G: P/current/manifest.json
  B->>G: P/current/{all eight payloads}
  Note over B,G: API outage/rate-limit: raw pointer S remains an alternate pinned path
  B->>B: Validate hashes and schemas; activate entire bundle
  B->>B: Persist one verified LKG bundle
```

A partially available commit is never activated. A mismatched/malformed/missing payload rejects the candidate. Local storage is one publication record; it is rehashed on recovery and never writes subscription/preference keys. Rollbacks to older discovery publications are rejected if a newer verified bundle exists. Failed reads recover a complete validated LKG, then a complete hash-validated Pages snapshot, with a degraded delivery label. Fallback data can be old and must retain source timestamps; fallback is not a successful fresh publication. The current Ferry Beach still is embedded as a JPEG data URI inside the checksummed webcam JSON (the physical Pages JPEG URL is also retained). This prevents a fresh capture time from labelling an old Pages image. The durable event-image index is an additional discovered data dependency: the manifest includes its coastal-history commit SHA and index SHA-256. Both verifier and browser validate that index, and saved-frame URLs use that same immutable history commit. Historical images therefore continue updating independently of Pages. This adds base64 overhead to one still, without duplicating the 24-hour image archive in each current publication. The push service worker has no fetch handler or offline cache; tests inject cache inconsistency anyway and require rejection.

The dashboard checks for a complete publication at each existing refresh cycle; it continues serving the prior complete bundle during candidate validation. EastCast uses the same loader and integrity boundary. Individual source freshness displays remain based on actual source timestamps. The application also fetches live NOAA/NWS observations directly; these are independent source products, not members of the generated eight-feed publication.

## Workflow responsibilities

| Path | Responsibility | Pages deployment |
|---|---|---|
| update-wind-and-publish application payload push/manual | Tests, browser checks, complete application artifact, data release | Yes |
| update-wind-and-publish scripts/workflow/tests-only push | Validate artifact and tests; publish data, coastal-data environment | No |
| update-wind-and-publish schedule/dispatch | Acquire/build/validate eight feeds; atomic data publication | No |
| capture-history | Durable independent history and camera archive | No |
| data-delivery-health | Verified pointer retrieval, freshness, persisted observations, workflow ledger | No |
| release-worker manual | Existing read-only preflight and guarded Worker/D1 release | No |

Refresh concurrency uses one shared publication group, no cancellation of the running publication, a 20-minute timeout, an eight-minute recent-publication deduplication gate for automatic requests, monotonic timestamp guard and a non-force Git push. A race fails safely rather than rebasing conflicting payloads. Next primary/backup invocation recovers automatically. Both ten-minute acquisition triggers remain enabled. Data activation precedes browser and Pages release stages, so a release-stage failure cannot block an already validated data publication. No Worker scheduling or notification code is changed by this remediation. History scheduling is preserved; pending-request cancellations remain an explicit limitation of GitHub's queue.

## Monitoring and 72 actual hours

`ops-validation/operational-validation.json` remains the durable store. Each improved sample requires immutable checksums, schemas and freshness; unavailable samples preserve prior history. `protocol=authoritative-ref-v2` begins the final post-release cohort only after the live application serves this release’s asset version marker. A data publication before Pages completion cannot start the acceptance clock. The assessment counts every elapsed ten-minute slot in its denominator, records missing/unhealthy slots and cannot complete early. It remains `collecting` before 72 elapsed hours and `review_required` afterwards; it does not manufacture automatic acceptance. The workflow ledger includes success, failure, cancellation and in-progress outcomes, event, SHA and run ID. A request-error metric is explicitly unavailable, not green. Existing independent integrity gate remains enforced. Read-only application and Worker health/configuration/cron probes are persisted with each hosted sample, and service unavailability fails the sample. Source errors and wind observation timestamps are retained separately from generated-file age.

Review after at least 72 hours: raw samples, distinct expected slots, workflow outcomes, longest publication gaps, dataset ages and external-source failures. Require >=99% expected opportunities and verified integrity, no unexplained staleness or mixed/corrupt activation, no data-only Pages deployments. Missing observations count against coverage. The earlier raw-pointer cohort and its failed workflow outcomes are retained in `cohort_history`; the final clock restarts after the revised design is actually deployed, rather than counting observations from an incomplete remediation as final acceptance. Source-generation thresholds remain wind/alerts/hazards/briefing/webcams 45 minutes, wave-runup 240 minutes, history 1,440 minutes, EastCast 90 minutes; publication delivery 30 minutes. These are delivery/generation thresholds, **not** claims that NWS issues forecasts every refresh. Marine observation freshness remains 45 minutes; camera previews 30 minutes; model issue/valid times remain visible independently. External source outages must be recorded separately from transport failure; unavailable data is never synthesized.

Limitations: no remote user-device LKG telemetry is collected (privacy and zero new backend). Sample success cannot prove every device's availability. Scheduler heartbeat still uses existing public Worker cron health; notification-channel health is distinct from dispatch acceptance and actual GitHub execution. Measured end-to-end publication latency is bounded by observation times, not assumed from run completion. A complete 72-hour acceptance report still needs accumulated production samples and review.

## Verification, costs and recovery

New deterministic tests cover pointer pinning, all-eight activation, checksum/malformed/missing/network rejection, whole-LKG recovery, cached corruption, rollback, supersession, >60-second propagation, time-regression guard and preserved failure history. Existing Worker subscription/preference and service-worker tests remain mandatory. Browser feed fixtures now carry matching checksums; production checks never replace manifests. Artifact verification requires the dynamically imported publication module. Run `bash scripts/validate-local.sh` with the pinned `tests/requirements-browser.txt` environment.

Public GitHub standard Linux runners and Pages retain existing zero-recurring-cost infrastructure. Cloudflare Worker/D1 schedules are unchanged, no paid service, API or overage was enabled. Existing free-tier usage must still be reviewed in the provider account; account-wide billing usage is not inferred from this repository. At a ten-minute cadence this change removes up to 144 unnecessary Pages deployments/day (4,320/30-day month) and their artifact uploads/registration waits. Dataset acquisition, history capture and webcam processing remain necessary. Baseline outcomes establish 463 completed Pages deployments (308 green runs plus 155 failures after Pages): 457 automatic and six code-push deployments. The new gating would have eliminated those 457 automatic deployments (98.7% of that baseline deployment count). Actual post-release elimination must be measured from job steps. Expected savings are the eliminated configure/upload/deploy/registration steps, not an unmeasured claim that the whole 111-second run disappears. Representative successful run 48441840515 spent 20 seconds in the eliminated configure/upload/registration/deploy steps (2 upload, 10 registration, 8 deployment). At 144 runs/day that is 48 gross runner-minutes/day, or 24 gross hours/30 days, before dedup-job and integrity overhead. This is a measured step cost extrapolation, not measured net savings. The extra dedup job and whole-bundle hashing are included overheads.

Rollback application code by reverting the remediation commit and deploying Pages with existing manual workflow. For data recovery, republish known-good data as a new validated commit with a current publication timestamp; do not rewind the branch or disable SHA checks. Retain actual dataset timestamps, so stale data is still visibly stale. Do not overwrite coastal-history or subscriber D1 data. Diagnose a rejected CAS by comparing branch heads; allow the next scheduled acquisition to republish rather than force-pushing. No notification test is needed for this change.


## Discovery correction demonstrated by the full data-only experiment

Run 48450730076 acquired and published `b6b7cfd5bd13aead` at immutable snapshot `0426d9c3d494a5166b9d950993a9051f2585fdea`. Immutable verification passed, but raw discovery remained on `4dd8ae94d5ac44dc` throughout twelve checks, despite unique query strings. This narrowed the remaining defect to raw branch-reference caching, after payload mixing had already been eliminated. The final design reads the GitHub reference API directly for the publication barrier. Browser API polling is capped at once per four minutes (15/hour/client), comfortably below the unauthenticated 60/hour/IP allowance for an individual client; shared-IP exhaustion uses the independently pinned raw-pointer fallback and then verified LKG. No API token is embedded in the site. CI uses its existing contents-scoped token (not a paid API), far below its normal 1,000 REST requests/hour/repository GITHUB_TOKEN quota. Unchanged immutable bundles are reused without downloading or hashing all eight feeds each minute. New due jobs have a two-minute timeout; publication jobs retain twenty minutes. No verification timeout was extended.


Final measured station cadence from seven days of authoritative NDBC realtime reports: 44007 median 10 minutes (999 timestamps, maximum gap 30 minutes); WEXM1 median 15 minutes (669 timestamps, maximum gap 15 minutes). At retrieval WEXM1's latest reported time was 01:00 UTC despite observation at approximately 01:58 UTC, confirming upstream delay rather than a SacoCast transport gap. The 45-minute operational observation limit is three WEXM1 or four-plus buoy reporting intervals; the existing marine UI withholds values after 60 minutes. These are conservative product requirements, separate from the 45-minute generated-feed threshold and 30-minute publication delivery threshold. No missing observation was fabricated. NWS RR9 issue/valid times remain disclosed separately from retrieval time; refreshing a snapshot does not imply a new forecast issuance.


## UTC opportunity accounting correction

The first post-release assessor used floor((sample_time - first_sample_time)/600). A first sample at 02:00:52 followed by routine checks at :10:45 and :20:53 could place two valid checks in one relative bucket and falsely invent an empty bucket. After 21.16 hours it reported 104/127 coverage even though every health sample was valid and the UTC cron windows were covered. The prior calculation, raw timestamps, failures and limitations are preserved in `validation-slot-correction-evidence.json`.

The corrected counter uses the actual cron schedule: the first eligible target is ceil(cohort_start_UTC/600)*600 and the last is floor(check_time_UTC/600)*600. Each eligible window retains its place in the denominator whether its sample is healthy, failed, cancelled indirectly, or absent. The initial partial window precedes the first scheduled target; its samples/runs remain explicitly counted as partial and are retained in raw records. No completed run outcome is removed from the workflow ledger. Health success is counted at most once per expected window. The same UTC alignment is used for workflow opportunity slots. This corrects clock jitter, not production outcomes, and does not reset the 72-hour start or erase the earlier rollout cohort. A failed or absent later window still lowers coverage. Before the first scheduled target the fraction is null, not a fictitious 100%.

Operational Git reads use depth-one fetches for the data branch and comparison commit; only the required trees are needed. The publisher already uses a depth-one clone. This prevents acquisition jobs from repeatedly downloading the growing immutable delivery history, including embedded JPEG revisions. Publication still uses a non-force push against the actual current head; shallow reads do not weaken the race guard.
