# SacoCast reliability remediation — owner report

Production remediation is deployed. The independent 72-hour validation is **collecting, not complete**. It began **2026-12-10 02:00:52 UTC** and cannot complete before **2026-12-13 02:00:52 UTC**. Its clock was not reset by the later monitoring calculation correction.

## Confirmed causes

Git commits were atomic, but separate mutable raw manifest and payload URLs were independently cached. Incident logs verified all eight immutable datasets, then received an older publication or mismatched mutable payload. Actual raw responses advertised a 300-second cache lifetime; twelve five-second retries could not establish a publication barrier. A production data-only experiment also disproved query-string cache busting. Exact-equality verification incorrectly rejected valid superseding publications. Browser loaders did not verify SHA-256 and could fall back file by file. Routine refreshes rebuilt Pages unnecessarily. Metadata-only health observations could be green while exact-target refresh verification failed; request exceptions could also discard retained validation history.

## Implemented architecture

Primary discovery now reads GitHub's authoritative branch reference, then retrieves the manifest and all eight datasets from one immutable commit. The browser verifies every hash/schema before activating the complete bundle. A validated raw-pointer path remains available for API outages/shared-IP quotas, followed by whole-publication last-known-good and explicit degraded Pages fallback. API discovery is capped at once per four minutes; unchanged bundles are reused. Newer valid publications are accepted; older, corrupt or incomplete candidates are rejected.

Current webcam JPEG bytes travel inside their checksummed feed. Saved-image history uses a checksummed index and frame URLs pinned to the durable history commit. These dependencies remain current without Pages rebuilds. History capture and guarded Worker releases remain separate. Worker scheduling/notification code and D1 subscriptions/preferences were not changed; no test notification was sent.

Publication is serialized, duplicate automatic requests are gated against committed publication time, timestamp regression is rejected, and concurrent non-fast-forward pushes fail safely. Application payload changes/manual releases retain build/test/deploy. Data, workflow, test and script-only changes use `coastal-data` and skip Pages deployment and its environment records. GitHub scheduling remains a backup to the existing Cloudflare primary.

## Quantitative evidence

| Indicator | Baseline | Post-deployment checkpoint |
|---|---:|---:|
| Refresh workflow outcomes | 308 success / 162 failure / 16 cancelled over seven days | 132 completed runs, all successful |
| Refresh failure rate | 33.33% | 0 observed in this partial period |
| Routine requests classified | 474 automatic requests in seven days | 125 full runs + six deduplicated requests |
| Routine Pages deployments | 457 completed in seven-day baseline | Zero executed across all 131 routine requests inspected |
| Full successful routine median elapsed time | 89 seconds | 79 seconds across 125 full runs; 11.2% lower |
| Verified expected delivery windows | Earlier implementation did not establish this reliably | 128/128 UTC cron windows through 23:22:54 UTC, 21.37 hours |
| Failed final-cohort health samples | Not comparable to old metadata-only recorder | Zero observed |
| Longest observed publication interval | 877.8 minutes in seven-day baseline including pre-Cloudflare gaps | 18.52 minutes; delivery threshold 30 minutes |

Workflow job evidence was fetched at the resume checkpoint before the accounting-only update; the later health snapshot is timestamped separately. The post-deployment workflow count includes 129 repository dispatches, two native schedules and one operational push. The routine subset includes owner-authorized validation dispatches; none are hidden or counted twice as successful schedule slots. The period is shorter than the baseline and **does not establish the 72-hour acceptance target yet**. Raw failed, cancelled, missing and pending outcomes remain explicit. See `post-deployment-summary.json` and per-job evidence.

The first slot counter falsely reported 104/127 because it anchored buckets to the first sample's completion second. Correcting to actual UTC cron targets on the identical timestamps gives 127/127. Three initial partial-window samples remain explicit; later failed or absent windows still lower coverage. `validation-slot-correction-evidence.json` preserves the prior calculation and raw observations. Earlier rollout failures and the superseded raw-pointer cohort are also retained, rather than erased.

## Tests, deployment and live verification

- **194 Python tests and 248 Node/Worker tests passed**, plus syntax, workflow contracts, artifact validation and pinned Playwright 1.60.0 Chromium suites. Coverage includes stale pointers/manifests, bad hashes, partial/malformed/missing data, timeouts, exhausted retries, >60-second propagation, supersession, concurrent Git pushes, older writes, cache inconsistencies, whole-LKG recovery, scheduling duplication, deployment eligibility and subscription/preference preservation.
- [Application release 48452060889](https://github.com/nycguy/saco-coast-watch/actions/runs/48452060889) passed Pages and hosted live verification on `147799066385f340fd19b803fe0a68647a476455`.
- [Full routine run 48453442960](https://github.com/nycguy/saco-coast-watch/actions/runs/48453442960) passed acquisition, publication and authoritative integrity verification with every Pages stage skipped.
- [Operational policy run 48453930446](https://github.com/nycguy/saco-coast-watch/actions/runs/48453930446) passed all validation using `coastal-data`, without redeploying Pages.
- [Final resource-only validation 48673244459](https://github.com/nycguy/saco-coast-watch/actions/runs/48673244459) and [corrected health 48671773861](https://github.com/nycguy/saco-coast-watch/actions/runs/48671773861) passed; Pages remained skipped.
- Fresh unmocked verification after approximately 21 hours checked **46 public assets**, desktop 1440px/mobile 390px, actual Coastal Briefing dialog, Camp Ellis forecast and EastCast. Both dashboard viewports used one verified immutable revision with no horizontal overflow or page errors. Current history and an actual embedded JPEG decoded successfully. Worker configuration and cron health were healthy.

Core commits: atomic delivery `8ea84e702570b31e7eaf5c28f8c9b4e4ff8af38c`; authoritative discovery `d1dc3bb4c85495776abe072940daa6e38e3ece70`; deployment eligibility `2e7510a652f9c41f3756aa08333b7e73dfd28bd2`; UTC accounting `b2ca91f3`; bounded operational Git fetches `ee8a53bc` (full SHAs in Git). Modified paths, all earlier failed release attempts, architecture sequences, recovery/rollback procedures and regression detail are in `REMEDIATION.md` and `VERIFICATION.md`.

## Costs, limitations and reviewing the final result

The design retains **$0 recurring operating cost**: existing public standard GitHub runners/Pages and existing free Cloudflare scheduling/Worker/D1; no paid service, API subscription, larger runner or automatic overage was enabled. Removing deployment steps eliminates up to 144 routine Pages deployments/day. A representative former deployment consumed 20 seconds in upload/registration/deploy, or 48 gross runner-minutes/day at that cadence, before accounting for the new dedup job. Measured median elapsed savings are 11.2%, rather than extrapolating the earlier unusually fast 55-second example to every run. Base64 still-image delivery adds storage/transfer overhead; unchanged bundle reuse limits repeat downloads. Account-wide billing usage outside this repository was not audited.

External-source limitations remain separately visible, including delayed station observations and intermittent NWS errors. NOAA/NWS observations were not fabricated or re-timestamped. Already-open legacy tabs must load the new application release to adopt the new loader; a one-time reload may be needed, rather than an ongoing manual refresh/deploy procedure. User-device LKG use is visible locally but is not aggregated into new subscriber telemetry; continuous availability on every device and physical iPhone PWA behavior are not claimed. Worker/public configuration and mocked preference tests were verified; production subscribers received no unsolicited test notification.

The [persistent validation record](https://github.com/nycguy/saco-coast-watch/blob/ops-validation/operational-validation.json) updates independently of this session. For large files use GitHub's **Raw** view. Review `assessment`, `workflow_metrics`, `cohort_history`, source limitations and raw entries. After at least 72 actual hours require >=99% expected refresh opportunities and verified integrity, no accepted mixed/corrupt publication, no unexplained staleness, no routine Pages deployment, no historical/subscription loss, and unchanged zero-cost operation. `review_required` after 72 hours is a request to evaluate evidence, not an automatic pass. No routine manual refresh is required.

## Release candidate: coastal intelligence

An isolated branch, `codex/coastal-intelligence-release-candidate`, adds a
source-aware Waves, Exposure & Impact Windows section, fixed next-24/72-hour
windows, a non-scoring driver-coincidence timeline and qualitative comparisons
for ten requested beaches. It preserves the current first-content ordering,
Camp Ellis RR9 limitations, Portland threshold scope, independent data
delivery, historical records, cameras, PWA behavior and $0 recurring-cost
architecture.

Candidate validation passed 198 Python tests, 31 Node/Worker tests, syntax and
assembled-artifact checks, the candidate 390px/1440px Chromium smoke, and the
existing Camp Ellis, tide/briefing, weather-alert and
responsive/accessibility browser regressions. The candidate has not been
deployed. The active final cohort remains unchanged and must be accepted after
2026-12-13 02:00:52 UTC before release actions are considered.

The candidate does not claim a beach-specific breaking-wave forecast, numeric
exposure rating, TWL product, NWPS/WW3 forecast or transferred Portland
threshold. NDBC 44007 remains offshore observation; NWS Coastal York remains
regional guidance; NWS RR9 remains point-specific Camp Ellis total-water
guidance. See `docs/COASTAL-INTELLIGENCE-RELEASE-CANDIDATE.md` for the
requirements matrix, screenshots, source validation and exact release
procedure.
