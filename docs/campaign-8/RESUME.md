# ENG-009 resume record

Branch: `implementation/coastal-platform-campaign-8`  
Baseline: `bc9aafd6f2209559595533931f728120e2d6bc1c`  
SCI-002 handoff: `71180294d32fba2334d637ac956296ea2e8b0f03`
SCI-002 Extension II: `c15348a97ae20ce9b26c8fe467e16b3ea2401650`
SCI-002 Extension III: `f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6`
SCI-002 Extension IV: `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40`
SCI-002 Extension V source: `e738631d0578254ab79b61042050bd6723af8bc4`
SCI-002 Extension V handoff: `2daf200486ed6dd52ad6907f8de45906d4459d95`
SCI-002 Extension VI producer head: `45a5c8ff996d06f0812d30bbb1289a67d60d1dec`

## Completed in this checkpoint

- Added exact SCI-002/GIS-005 provenance and AOI lineage reconciliation.
- Added an isolated, touch-friendly 3D research viewer backed by an explicit
  non-observational fixture; no private scientific bytes were acquired.
- Added Campaign VIII build/qualification scripts and regression tests.
- Preserved legacy root, EastCast and Campaign VII routes.
- Code checkpoint `cc53af8754cc649e388ed53f57bfe57121222061` built candidate
  `sacocast-campaign8-cc53af8754cc`; qualification passed with 54 datasets.
- 359 Python and 272 Node/Worker tests passed; research smoke passed at
  390/1440 CSS px and inherited Campaign VII shell smoke passed at all six
  widths.
- Full validation reached the known legacy remote-tile gate (0/18 loaded,
  blankFraction 0.9871); the configured HTTPS preview returned
  `ERR_TUNNEL_CONNECTION_FAILED`.
- Targeted continuation materialized the exact 27-entry GIS-005 compact
  package from `b86a0fd89142a7ca03838d08fc97792d49741586`; all hashes and the
  upstream 3-test suite passed, and the stale road CSV was corrected.
- Code checkpoint `ed746c153f3d93b8594730ff8cc6f755a7936b3f` built and qualified
  candidate `sacocast-campaign8-ed746c153f3d`; 361 Python tests passed and the
  exact-candidate research smoke passed at 390/1440 CSS px.
- Code checkpoint `1f0a38f91ffef7a816a15cf95d5ed923ecb6b8d3` adds the
  permission-cleared roadway QC consumer from handoff
  `3b171b69d7a2b136b3c35e31d8403ce78c054f6d`. The consumer preserves 145/145
  exact composite matches and zero missing samples; explicit
  terrain-centerline, confirmed near-intersection, unsupported pavement-survey,
  provenance and disabled-operational-use semantics are regression-tested and
  rendered in Atlas. Candidate `sacocast-campaign8-1f0a38f91ffe` qualified with
  55 datasets; 364 Python and 272 Node/Worker tests passed; roadway and
  research browser smoke passed at 390/1440 CSS px.
- After rebinding the candidate server to `0.0.0.0:8765`, independent HTTPS
  retrieval still returned `ERR_TUNNEL_CONNECTION_FAILED`; the hosting decision
  remains unchanged.

## Consolidated parallel completion checkpoint

- Code checkpoint `88d3487eb63a99a01b0cf3abd5256111d6265b22` builds candidate
  `sacocast-campaign8-88d3487eb63a` with 56 datasets; candidate qualification
  passed.
- Extension IV consumer qualification passed with exact producer output
  hashes, 111 profile rows, 55/57 Eagle and 46/54 Island supported stations,
  class-2 access/interior distributions, distinct municipal scenarios and an
  explicit EPT vertical-reference limitation. Extension V was not available
  and was not inferred.
- Stream C added 7 isolated PWA/notification qualification tests; the full
  deterministic run passed 379 Python and 272 Node tests. No live enrollment,
  push, Worker/D1 or subscriber state changed.
- The legacy validation harness now uses an isolated port. Full validation
  passed deterministic/artifact stages and reached the genuine remote-tile
  limitation: 18 requested, 0 loaded, blankFraction 0.9871; five camera
  markers and map controls were present.
- Owner preview transport remains `ERR_TUNNEL_CONNECTION_FAILED`; physical
  iPhone Safari/Home Screen/VoiceOver and owner release authorization remain
  open.

## Open gates

HTTPS preview rendering, owner review, physical iPhone Safari/Home Screen/
VoiceOver, SCI-002 scientific maturity, OPS-001, NOTIFY-004/005 and any
production authorization remain open. The hosting decision is recorded in
`docs/campaign-8/HOSTING-DECISION.md`; no repeated tunnel attempts are planned
without changed runtime evidence.

## Final integrated qualification checkpoint

- Code checkpoint `f0ea6cf4d008701cd530366bf7792c19ca8b3866` is published on the assigned branch.
- Clean candidate `sacocast-campaign8-f0ea6cf4d008` qualified with 58 datasets; exact research, roadway-QC and Extension V/VI browser smoke passed at 390/1440 CSS px.
- Accessible basemap-failure fallback passed with tile requests intentionally aborted; the real-tile validator still records 18 requested, 0 loaded and blankFraction 0.9871, so remote tile availability is not falsely marked passed.
- Notification validity-window gates and dirty-tree candidate enforcement are regression-tested. Optional webcam dependency failure is isolated from publication and durable history with no apt package install; focused webcam/reliability regressions pass.
- OPS-001 is complete for observation but remains `review_required`: 72.5 hours, 435/435 healthy delivery slots, zero missing/unhealthy, 442 successful/2 failed/1 in-progress workflow conclusions and 432 successful-run slots. Both failures were optional webcam `apt-get update` HTTP 403, not delivery-slot failures.

## Next action

Owner opens the exact HTTPS candidate when available and completes physical
Safari/Home Screen/VoiceOver review plus the remaining scientific, QA, OPS and
notification gates. Do not merge or deploy.

## Integrated coastal intelligence continuation

- Implementation checkpoint `38fd0c37d713b64f94dfd94466803da64f67207a` is
  published on the assigned branch. It consumes corrected SCI-002 Extension V
  source `e738631d0578254ab79b61042050bd6723af8bc4` with handoff
  `2daf200486ed6dd52ad6907f8de45906d4459d95`, and Extension VI source head
  `45a5c8ff996d06f0812d30bbb1289a67d60d1dec`.
- Candidate `sacocast-campaign8-38fd0c37d713` qualified with 58 datasets. The
  compact consumers preserve V's 76 segments/30 roads/7,231.82 m centerline
  and VI's native NAVD88, `Mean Low Water`, provisional snapshot, tidal
  crossing and empty-query semantics. No operational claim or raw restricted
  product is promoted.
- Independent checks passed at 381 Python and 273 Node/Worker tests, plus
  Extension V/VI, GIS/roadway, research-gallery and integrated science browser
  smoke at 390/1440 CSS px using Chromium 156. The full validator reached the
  genuine remote-tile gate: 18 requested, 0 loaded, blankFraction 0.9871;
  accessible fallback passed.
- Legacy root/EastCast/Campaign VII identity is retained deliberately as a
  compatibility surface; the new Campaign VIII evidence is isolated in the
  candidate's integrated research panel. OPS successor evidence is review-only
  and not accepted.

## Extension VII advanced intelligence checkpoint

- Code/test checkpoint `9f1e77041e4cbff886953a52755dbb81a52563a3`; candidate
  `sacocast-campaign8-9f1e77041e4c` qualified with 65 datasets.
- Consumed SCI-002 Extension VII source `53de6e622415fa63e7f90763d70ce465719b86b5`
  and producer basis `1878e165295329eb4cfe5d2567b1bd14fd0f0889`. Six compact
  artifacts are exact byte/hash verified; source rights and research maturity
  remain visible.
- Added the selectable mobile-first historical atlas, offshore NDBC QC and
  forecast-pair gate, hypothetical roadway network sensitivity, exact-AOI
  building attribute summary and terrain uncertainty/validation panel. All
  outputs remain research-only and fail closed for operational use.
- 390 Python and 273 Node/Worker tests passed; Extension VII, V/VI, roadway and
  research Chromium smokes passed at 390/1440 CSS px. Extension VIII has no
  qualified published handoff in the latest register and was not integrated.

Remaining owner/external gates are unchanged: exact authorized HTTPS transport,
physical Safari/Home Screen/VoiceOver, OPS-001 acceptance, notification gates,
scientific maturity/rights and separate release authorization. The known real
map-tile result remains 18 requested/0 loaded, blankFraction 0.9871.

## Owner-directed full-backlog E0–E8 continuation

The durable queue is `docs/campaign-8/LONG-RUN-QUEUE.md`. E0 recovery and E1
Extension VIII integration are tested; E2 GIS/data-contract, E3 core/PWA
compatibility, E4 notification UX, E5 notification backend, E6 independent
qualification and E7 candidate preparation are independently executable or
qualified at this checkpoint. E8 is held as reserve because no new actionable
defect remains after the full regression and artifact checks.

The current exact branch checkpoint is `ba6a26de278126bd8967a25dd12c7cd727b95844`.
Candidate `sacocast-campaign8-ba6a26de2781` has 73 datasets and passed the
independent qualifier. Extension VIII source checkpoint
`7406a92a184c76f938e70476ee16dcbd0541d2be` is hash-bound; the 98-event
catalogue and spatial controls are integrated research-only. Full Python
discovery passed 394 tests, combined Node/Worker/platform tests passed 273,
and all Extension V/VI/VII/VIII, roadway and research browser smokes passed at
390/1440 CSS px. The prescribed validator passed deterministic and fallback
stages before the genuine 18-request/0-loaded remote tile gate.

Restart by fetching the assigned branch, reading the queue, and skipping the
verified packages. The remaining executable next action is owner review of the
exact HTTPS candidate and physical Safari protocol; production, merge,
notification delivery, OPS acceptance and scientific maturity gates remain
separate.

## Full-backlog notification continuation

The latest integrated code checkpoint is
`c14a3483e4261afd227bbf5cb5b456bb0736ddbe`; its recovery/state checkpoint is
tracked separately in `PROJECT_STATE.json`. NOTIFY-002 is published on
`implementation/coastal-platform-notification-ux` at `736ff01`, and NOTIFY-003
is published on `implementation/coastal-platform-notification-backend` at
`d1b9181`. Their tested changes are integrated into the assigned branch.

The root Alerts UI and backend now share configurable quiet hours, the
qualified `America/New_York` DST-aware timezone and canonical
`criticalHazardOverride` behavior. Quiet events remain retryable; only
explicitly qualified critical hazards bypass quiet hours when enabled. Focused
UX tests passed 7/7, Worker tests 134/134 and the repository-wide Node suite
283/283. Migration `0007` is additive and owner-controlled; it was not applied
to live D1.

The full-backlog research consumer is pinned to SCI-002 checkpoint
`68d683ce810b4828d82942caa10f7c523ffc58bf`, with 19 sanitized exact products.
The interactive evidence explorer retains 98 episodes, 54 descriptive
clusters, 921,179 qualified archive rows and zero eligible forecast pairs as
research-only evidence. The current candidate is
`sacocast-campaign8-c14a3483e426` with 91 datasets and a passing qualifier.
No HTTPS owner preview, physical iPhone acceptance, NOTIFY-004/005 acceptance,
OPS acceptance, scientific gate closure or production authorization is claimed.

## Final Candidate Independent-Readiness Continuation

- New qualified SCI-002 source: `36c268fe7f52c8b484ed7a73f936db455f106057`.
  Exact handoff/manifest hashes are recorded in the consumer and copied into
  the candidate; NDBC benchmark, building query/AOI counts, roadway derivative
  discrepancy and bathymetry gates remain research-only.
- Integrated checkpoint: `74adcc34927e81cd0a7fe269d4d50bffd1450c0c`.
  Candidate qualification passed with 93 datasets. Independent tests passed
  399 Python and 283 Node/Worker tests, including 5 continuation tests;
  browser smoke covered 320/375/390/430/768/1440 CSS px without overflow and
  exercised continuation focus controls.
- The authorized HTTPS route remained unavailable (`ERR_TUNNEL_CONNECTION_FAILED`,
  HTTP 403 tunnel refusal). No unchanged tunnel retry is planned. Physical
  iPhone review, NOTIFY-004/005, OPS acceptance, scientific maturity and
  production release remain owner-controlled gates.

Next restart action: fetch the latest assigned checkpoint, preserve the
qualified local candidate, and wait for changed HTTPS transport or owner
device evidence. Do not merge, deploy or mutate live notification state.

## ENG-009 targeted continuation v1.0 restart checkpoint

The Island View Street derivative-identity continuation is complete for its
authorized scope. The implementation branch remote is
`ec1a8531e526a4225ba12032fdc5bf89a40852c9`, based on engineering baseline
`2b3010a38b15806b8fadbb61ba302fa2b5fa7190`; the immutable science source is
`9cf8348035369f4a9499f7f269b07186f9601614`. The clean local candidate is
`sacocast-campaign8-ec1a8531e526` with 96 datasets and a passing qualifier.

The exact five authorized source assets, their byte counts and SHA-256 values
are recorded in `data/research/sci-002-full-backlog/island-view-street-identity-consumer.json`.
The consumer and Atlas expose only the research identity/measurement roles for
Island View Street E911 OBJECTID 103539, with the 115-row profile and two
authorized visuals. Production eligibility, pavement use and operational
inference remain false/open.

Actual verification: 402 Python tests, 283 Node/Worker tests, 3 focused tests,
candidate validation/qualification, syntax checks, and browser smoke at
320/375/390/430/768/1440 CSS px passed. Browser evidence used explicit
`/usr/bin/chromium` 156.0.8078.79 because the managed Playwright cache was not
installed. The prescribed full validator stopped at the genuine external map
gate (18 requested / 0 loaded, blankFraction 0.9871); do not repeat that tile
attempt without changed provider/network evidence. HTTPS owner preview remains
`ERR_TUNNEL_CONNECTION_FAILED` / HTTP 403 CONNECT refusal, and physical Safari
acceptance was not performed.

On restart, fetch and verify the assigned branch remote head, then rerun only
the targeted identity validator, clean candidate qualifier and prescribed
identity/browser smoke if changed evidence requires it. Do not re-import the
immutable source, retry unchanged remote tiles, merge, deploy, open a PR,
enable notifications, or change production state.

## ENG-009 targeted continuation v1.3 recovery checkpoint

The bounded displayed-image integrity correction is implemented at code commit
`1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a`, from baseline
`0ca8f7f2570a46534b0543b78fd526d8b0b04b12`. The immutable science source
remains `9cf8348035369f4a9499f7f269b07186f9601614`; no source asset or
measurement changed.

The old split-response weakness was reproduced with same-dimension red PNGs:
the baseline displayed the image-request bytes while hashing separate fetch
bytes. The successor makes one authenticated fetch per role, validates status,
byte count, SHA-256 and decode dimensions, then displays only the Blob made
from those exact bytes. Corrected split directions, alternating responses,
valid current and valid LKG publication, wrong-byte/decode failures, repeated
Atlas navigation and Blob URL lifecycle all passed. Pending/invalid states
contain no figures or table. Positive identity smoke passed at
320/375/390/430/768/1440 CSS px.

Clean candidate: `sacocast-campaign8-1f3e724c6da1`, 99 datasets, qualifier
passed. Evidence and exact commands are in
`docs/campaign-8/evidence/PHASE2-IMAGE-INTEGRITY.json`. Python 403 and
Node/Worker 283 passed. The separate recovery documentation checkpoint is
`0b1f80074e8e455c5823c3d8fac7014d4dd9b1f9`, distinct from the code checkpoint.

Open gates: independent regular-Chat review, exact HTTPS owner preview,
physical Safari/Home Screen/VoiceOver, OPS/notification/scientific maturity
and release authorization. The unchanged 18-request/0-loaded remote-tile
limitation was not retried; no production, Worker/D1, subscriber, schedule,
notification, merge or main-branch action occurred.

## ENG-009 targeted continuation v1.2 restart checkpoint

The registered integrity correction is complete on implementation checkpoint
`cf21942f60d77042335eb0349344a00fa69c8bff`, based on engineering HEAD
`a1a929b65dca4944baf2a2bb095ca5efba89c0d8` and immutable source
`9cf8348035369f4a9499f7f269b07186f9601614`. The durable recovery/state
checkpoint is the subsequent documentation commit recorded in the scoped
register; it is intentionally distinct from the code checkpoint.

Candidate `sacocast-campaign8-cf21942f60d7` qualified with 99 datasets. Exact
current or cached consumer/profile bytes require independent manifest and
SHA-256 evidence; wrong cached numerical readings, missing manifest evidence,
corrupt PNGs and substituted decodable PNGs all fail closed. Both image
responses match pinned bytes and decode at map `1601x526` and profile
`1781x882`; positive browser coverage remains 320/375/390/430/768/1440 CSS px.

The 403-test Python suite, 283-test Node/Worker suite, 4-test focused suite,
candidate qualifier, validator, roadway-QC smoke and final-readiness smoke
passed. The full validator retains the genuine external map gate of 18
requested/0 loaded tiles with `blankFraction=0.9871`; HTTPS owner transport and
physical device acceptance remain unverified. Do not repeat unchanged tile or
tunnel attempts, reacquire science, merge, deploy, open a PR or mutate live
notification/production state.

## ENG-009 targeted continuation v1.2 restart checkpoint

The registered integrity correction is complete on implementation checkpoint
`cf21942f60d77042335eb0349344a00fa69c8bff`, based on engineering HEAD
`a1a929b65dca4944baf2a2bb095ca5efba89c0d8` and immutable source
`9cf8348035369f4a9499f7f269b07186f9601614`. The durable recovery/state
checkpoint is the subsequent documentation commit recorded in the scoped
register; it is intentionally distinct from the code checkpoint.

Candidate `sacocast-campaign8-cf21942f60d7` qualified with 99 datasets. Exact
current or cached consumer/profile bytes require independent manifest and
SHA-256 evidence; wrong cached numerical readings, missing manifest evidence,
corrupt PNGs and substituted decodable PNGs all fail closed. Both image
responses match pinned bytes and decode at map `1601x526` and profile
`1781x882`; positive browser coverage remains 320/375/390/430/768/1440 CSS px.

The 403-test Python suite, 283-test Node/Worker suite, 4-test focused suite,
candidate qualifier, validator, roadway-QC smoke and final-readiness smoke
passed. The full validator retains the genuine external map gate of 18
requested/0 loaded tiles with `blankFraction=0.9871`; HTTPS owner transport and
physical device acceptance remain unverified. Do not repeat unchanged tile or
tunnel attempts, reacquire science, merge, deploy, open a PR or mutate live
notification/production state.

## ENG-009 targeted continuation v1.1 restart checkpoint

The registered failure-handling rework is complete. The implementation remote
head is `8270ca3b70a77de0a32db0ef356b52c1be14b0fe`, verified fast-forward from
v1.0 `e0c7b6163e811236593b56c37e00152ab553fe1c`; source remains pinned to
`9cf8348035369f4a9499f7f269b07186f9601614`. Candidate
`sacocast-campaign8-8270ca3b70a7` has 96 datasets and passed qualification.

The browser gate is now fail-closed: semantic validation runs before the
Island View table is rendered, invalid LKG data is discarded rather than
displayed, and both local PNGs must load/decode with positive dimensions before
measurements appear. Deterministic tests reject all 12 registered invalid
fixture classes. Positive image decode proof passed at 320/375/390/430/768/1440
CSS px; roadway-QC and final-readiness regressions passed.

Actual commands/results: 403 Python tests and 283 Node/Worker tests passed;
`python3 scripts/validate_island_view_street_identity.py` passed five pinned
artifacts and 115 rows; clean candidate build/qualifier passed; browser tests
used `/usr/bin/chromium` 156.0.8078.79 because managed Playwright was absent.
The known full-validator external map gate remains 18 requested / 0 loaded,
blankFraction 0.9871. HTTPS owner preview and physical Safari were not
verified.

Next restart action is only to fetch/verify the remote head and rerun the
targeted validator, qualifier and browser smoke if new evidence changes. Do
not reacquire source, retry unchanged external tiles, merge, deploy, open a PR,
enable notifications, or change production state.
