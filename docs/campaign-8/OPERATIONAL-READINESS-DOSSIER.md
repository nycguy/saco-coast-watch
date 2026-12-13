# ENG-009 operational-readiness dossier

Evidence captured 2026-12-13 UTC for Streams D/E. This dossier is read-only
and records actual OPS-001 and FCST-002 evidence without accepting a cohort,
provisioning infrastructure, enabling schedules, changing production or
claiming forecast skill.

## OPS-001 actual cohort

Source: `origin/ops-validation` at `43a86e1a4a5ad5dc7c9fa23a47f34e072ca872af`,
file `operational-validation.json`. The authoritative record is complete for
the observation window but remains review-required; no automatic acceptance is
inferred.

| Measure | Actual evidence |
| --- | --- |
| Cohort start | `2026-12-10T02:00:52Z` |
| Latest observed sample | `2026-12-13T02:30:44Z` |
| Elapsed at latest sample | 72.5 hours |
| Required completion boundary | `2026-12-13T02:00:52Z` |
| Expected 10-minute opportunities | 435 |
| Verified healthy slots | 435 |
| Missing or unhealthy slots | 0 |
| Observed delivery success fraction | 1.0 |
| Longest observed publication interval | 19.9667 minutes |
| Consecutive failed samples | 0 |
| Assessment status | `review_required` |
| Automatic acceptance | `false` |

The retained file contains the historical validation entries and preserves
older stale/unavailable samples. The completed workflow metrics separately
report 432 successful-run slots, conclusions of 442 success, 2 failure and 1
in-progress. The two failed runs (`48961682261` and `48925498249`) failed in
the optional “Capture current coastal webcam previews” step when `apt-get
update` received HTTP 403 from `packages.microsoft.com`; they did not create a
missing or unhealthy data-delivery slot. Workflow success is not equivalent to
a healthy delivery slot.

The register correctly remains `review_required_not_accepted`. The remaining
owner dependency is explicit review/acceptance of the original criteria,
historical stale/unavailable evidence and workflow-failure applicability.
There is no subscriber/device telemetry; local last-known-good use is not
delivery acceptance.

## FCST-002 actual capture and infrastructure boundary

Source: `origin/research/coastal-prospective-capture` at
`9cdb8837e952670be04d80053111deba7fab2b63`, with the current coordination
register and `docs/forecast-verification/FCST-002-INFRASTRUCTURE-OWNER-REPORT.md`.

### Actual scientific capture

- Collection: `fcst-002-20261212T135720Z`.
- Two issued forecasts, 139 observations and 278 candidate comparisons.
- Eligible pairs: 0; no forecast accuracy or skill claim is supported.
- Private compact bundle: 33,725 bytes, SHA-256
  `d72d824958a969a8eaff2dc676c1c2183e528e1524106d2c0cb20311c31e6880`.
- Raw bytes: 260,403; normalized bytes: 207,898.
- Private retrieval checksum verified; owner-only private storage.
- Focused tests: 29; regression baseline: 341 Python and 261 Node tests.

This capture is actual evidence, but it does not authorize unattended
recurring operation or establish a compatible Camp Ellis/GYX forecast and
independent-observation pair.

### Approval-gated templates and dry-run boundary

The implementation is complete as public-safe templates, not as active
infrastructure:

- `infra/fcst002-private-repository-template/.github/workflows/fcst-002-research-capture.yml`
  supports one UTC six-hour schedule (`0 */6 * * *`), repository dispatch and
  manual recovery. It uses serialized concurrency, deterministic slot
  identity, a five-minute job limit, bounded capture/bundle steps and 90-day
  artifact retention. It is not registered or active in this public
  repository.
- `infra/fcst002-research-dispatcher/` is a no-binding Worker template with
  one six-hour Cron Trigger, at most two dispatch attempts and a read-only
  `/health` response. It has no production binding and was not deployed.
- The public repository had six registered workflows; the FCST-002 workflow
  lookup was `404_not_registered_from_default_branch`. Eight unrelated private
  repositories were visible, no dedicated research repository existed and
  current Actions artifacts were 0.
- The selected environment had no Cloudflare credentials or Wrangler client;
  no research Worker, storage binding, secret, schedule or external resource
  was created.

The bounded pre-activation sequence is: owner verifies actual GitHub plan,
private Actions minutes, artifact allowance/retention, repository access and
hard `$0` billing; owner verifies Cloudflare free-plan capacity, trigger
headroom, billing lock and isolation; owner approves the exact private
repository and scoped dispatch credential; then run fixture failure/recovery,
duplicate, checksum, timeout, oversized-bundle and one actual capture/private
retrieval dry runs. Only after those results does the owner separately approve
one recurring scheduler and four expected six-hour opportunities over 24
hours. The native schedule and Worker must not be enabled concurrently.

Planning controls are 360 opportunities per 90 days, a 1 MiB per-run bundle
cap, a 400 MiB rolling stop threshold, a 1,800 runner-minute planning bound,
120 seconds collector runtime and eight source attempts with one retry per
request. These are safety bounds, not account-quota measurements. The target
recurring cost remains `$0`.

## Operational and release reconciliation

### ENG-009 continuation reconciliation

The newer read-only OPS successor `dcc4d58c2b2ad7e7c049271f6d9e9cca5a164dcc`
adds one healthy observed slot: 434/434 healthy, zero missing or unhealthy,
100% observed delivery, a 19.9667-minute longest interval and zero consecutive
failed samples. Two webcam-publication workflow failures and one in-progress
run remain owner review items; the matching monitor runs served the prior
last-known-good manifests. This evidence observes production workflow
revisions, not the isolated ENG-009 candidate, so status remains
`review_required_not_accepted`.

| Gate | Current state | Owner dependency |
| --- | --- | --- |
| OPS-001 72-hour cohort | 72.5h complete, 435/435 healthy observed slots, review-required; not accepted | Owner reviews history and the two isolated optional-webcam workflow failures |
| FCST-002 capture | Actual bounded capture, 0 eligible pairs | No skill claim; retain research-only interpretation |
| FCST-002 provisioning | Not authorized or performed | Approve exact private repository, access and account readbacks |
| FCST-002 recurring activation | Not authorized or performed | Separate approval after dry run and quota/security checks |
| Campaign VIII HTTPS/Safari | Unverified; prior tunnel failure retained | Owner provides changed isolated HTTPS transport and device evidence |
| Production release | Not authorized | Owner authorization plus existing QA/notification/scientific gates |

## Release, rollback and deactivation order

1. Finish and owner-accept OPS-001 independently; do not infer acceptance from
   the current healthy partial window.
2. For FCST-002, record actual account/billing readbacks and owner approval
   before creating the private repository or adding the scoped credential.
3. Run the isolated fixture and one-capture/private-retrieval dry-run sequence;
   inspect ledger, health, checksums, retention and log redaction.
4. Approve and test the isolated dispatcher with its Cron Trigger disabled;
   then separately authorize exactly one recurring scheduler and observe four
   six-hour slots over 24 hours.
5. Reconcile ENG-009 HTTPS/device, QA-001, NOTIFY-004/005 and scientific gates
   before any production authorization. No step here changes main, Pages,
   Worker/D1, schedules, subscribers or notifications.

If an FCST-002 run fails or approaches a verified cap, disable the one active
scheduler, preserve the last-known-good private ledger/bundle, revoke the
scoped dispatch token if needed, and use a bounded manual recovery for named
missing slots. Deactivation disables the private workflow/dispatcher trigger
and preserves private research records according to the owner retention
decision. OPS-001 rollback is a release/monitoring decision, not a reason to
rewrite or shorten the cohort. The Campaign VIII candidate rollback remains
preview expiry/stop plus the existing production last-known-good procedure;
no new production state is introduced here.

## Latest OPS-001 register refresh

The latest read-only `ops-validation` handoff is
`44835535681797d1a97552c19180452cfd569145`, with 74.16 elapsed hours, 445
expected and 445 verified healthy delivery slots, zero missing or unhealthy
slots, and a 1.0 observed delivery fraction. Workflow conclusions are 452
successful, 2 failed and 1 queued, with 442 successful-run slots. The two
failures remain isolated to optional webcam dependency installation
(`packages.microsoft.com` HTTP 403). The register status remains
`review_required_not_accepted`; no automatic acceptance or production change
is inferred.

## Open owner dependencies

1. Review and accept OPS-001 only after the `2026-12-13T02:00:52Z` boundary,
   including historical stale/unavailable samples and workflow/run evidence.
2. Decide whether to authorize a specific private FCST-002 repository and
   isolated dispatcher after obtaining actual quota, billing and access
   readbacks; do not treat published planning limits as measurements.
3. If approved, authorize recurring activation separately after the bounded
   dry run; keep one scheduler only.
4. Provide the changed isolated HTTPS transport and complete the physical
   Safari/Home Screen/VoiceOver review for the exact Campaign VIII candidate.
5. Keep production release authorization, notification acceptance and
   unresolved scientific maturity/forecast-skill gates separate.

## Final candidate operational reconciliation

The final-readiness candidate remains isolated and nonproduction. Local
qualification passed with 93 datasets, 399 Python tests, 283 Node/Worker
tests and six-width responsive smoke. The SCI-002 continuation is research
only and does not change operational forecasts, notifications or delivery
health. OPS-001 remains `review_required_not_accepted` at 74.16 hours with
445/445 healthy slots; its two optional-webcam HTTP 403 failures remain
publication-resilience review items, not evidence of delivery acceptance.

The exact authorized HTTPS route still returns tunnel failure, so no owner
device or Safari acceptance is claimed. Release/rollback remains preview
expiry/stop with the prior candidate retained; no production, Worker/D1,
subscriber, schedule or recurring-cost state changed.
