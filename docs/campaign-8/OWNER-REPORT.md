# ENG-009 Campaign VIII owner report

Status: consolidated Campaign VIII engineering qualification complete; production and owner gates open.

The assigned branch begins at the verified ENG-008 checkpoint and consumes the
SCI-002 incremental handoff without repeating scientific acquisition. GIS
lineage, compact derivative integrity, explicit research fixture behavior,
legacy compatibility and version-aware candidate qualification are implemented.

## Final integrated qualification checkpoint

- Code checkpoint: `f0ea6cf4d008701cd530366bf7792c19ca8b3866`
- Candidate: `sacocast-campaign8-f0ea6cf4d008`; clean-tree build and qualifier passed with 58 hashed datasets.
- Publication manifest: 58 datasets, publication id `a9d6c485af6060df`, SHA-256 `344f31581f7a2893168fa2e91df2777d26eeb0dc74e682dbb137964486e5a2d2`.
- Review metadata: SHA-256 `5112baeb44ad377051f57a6fc8f2bd602683f8fcaf80e4eee3454af50137aa59`.
- Added a bounded accessible map fallback that exposes local camera, shoreline and official-alert semantics when remote basemap tiles fail; it does not mask the remote-tile limitation or infer unsupported hazard geometry.
- Added notification `validFrom`/`validTo` enforcement with malformed, not-started and expired-window regressions. Candidate builds now fail closed when the source tree is dirty.
- Consumed and rendered qualified SCI-002 Extensions V and VI as a dedicated research-only panel. Extension V/VI browser smoke, research gallery and roadway-QC smoke passed at 390/1440 CSS px; accessible map-fallback smoke passed with aborted tile requests.
- Full deterministic validation passed 386 Python and 273 Node/Worker tests, syntax, artifact and candidate stages. The prescribed validator reached the genuine legacy map-tile assertion: 18 requested, 0 loaded, blank fraction 0.9871; this remains an external tile-delivery limitation.
- Optional webcam capture no longer runs `apt-get` or allows a package-source 403 to fail publication. Available `ffmpeg` remains bounded; missing/failed capture publishes an explicit unavailable state while authoritative data and durable history continue. Collector/history/workflow regressions passed.
- No production, Worker/D1, subscriber, notification, schedule or recurring-cost state changed.

## Verified consolidated checkpoint

- Prior consolidated code checkpoint: `88d3487eb63a99a01b0cf3abd5256111d6265b22`
- Prior candidate: `sacocast-campaign8-88d3487eb63a`; qualifier passed with 56 hashed datasets.
- GIS-005: 27/27 artifacts and 25,445,058 bytes hash-verified; upstream product suite 3/3 passed; stale road CSV repaired.
- SCI-002 Extension II: exact checkpoint `c15348a97ae20ce9b26c8fe467e16b3ea2401650`; 41 event segments, 1,318 descriptive comparisons, 0 qualified change cells. Extension III `f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6` was consumed; Extension IV `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40` remains qualified.
- Extension V source `e738631d0578254ab79b61042050bd6723af8bc4`, handoff `2daf200486ed6dd52ad6907f8de45906d4459d95`: six producer files matched exact byte/hash manifests; corrected modeled road scenarios are 76 segments, 30 named roads, 7,231.82 m centerline with HAT 3.174 m, HAT+1.6 163.851 m and HAT+3.9 2,383.505 m. These are modeled intersections only, not flooding, pavement, closure or risk.
- Extension VI producer head `45a5c8ff996d06f0812d30bbb1289a67d60d1dec`: four compact products matched exact manifests. The panel preserves the provisional native NAVD88 Camp Ellis snapshot, event-level USGS anchors, H08258 Mean Low Water wording, 361 exact-AOI footprints, Ferry Rd MCP 297 and empty-query-not-absence semantics. The declared handoff discrepancy is retained for SCI-002 correction; no operational eligibility was added.
- Tests: 379 Python; 273 Node/Worker controls; syntax and JSON checks passed.
- PWA/notification qualification: 7 isolated tests passed, including manifest/scope/icons, standalone/Home Screen gate, accessibility, fail-closed eligibility, payload compatibility, additive migration/rollback mocks and candidate hash closure. No real enrollment, delivery or production mutation occurred.
- Extension IV consumer: exact source-output hashes verified; 111 station rows; Eagle 55/57 and Island View 46/54 visible-pavement-supported stations; class-2 access/interior distributions and municipal scenario separation are research-only; EPT vertical CRS limitation retained.
- Exact-candidate roadway and research browser smoke passed at 390/1440 CSS px; screenshots are under `work/campaign8-consolidated-final/screenshots/`.
- Prescribed full validator passed deterministic Python/Node, syntax and assembled-artifact stages, then reached the real legacy map assertions on an isolated port: 18 tiles requested, 0 loaded, blank fraction 0.9871. Map geometry, controls and five camera markers were present. This is the remaining external remote-tile limitation, not a selector mismatch.
- Configured HTTPS retrieval again returned `ERR_TUNNEL_CONNECTION_FAILED`; physical Safari/Home Screen/VoiceOver remains unverified.

## Roadway QC consumer closure

- Exact SCI-002/GIS-005 handoff `3b171b69d7a2b136b3c35e31d8403ce78c054f6d` was consumed without private archive retrieval.
- The compact consumer audit preserves 145/145 exact composite matches, zero missing samples and NOAA source code 2 precedence for all candidates.
- Eagle Avenue remains `2.680000066757202 m` / `8.792651137654861 ft` NAVD88; Island View Avenue remains `2.9000000953674316 m` / `9.514436008423331 ft` NAVD88.
- The Atlas candidate displays source/date/CRS/units/datum, native nearest-neighbor method, cell-center offsets and explicit `terrain_centerline_candidate`, confirmed `near_intersection` and unsupported `pavement_survey` semantics. Operational use is disabled.
- Roadway consumer smoke and the research gallery passed at 390/1440 CSS px. No local-minima gap-bridging defect was present in the owned consumer path; the fail-closed NoData/no-gap-bridging rule is regression-tested.

The candidate is development-only. No production deployment, Worker/D1 change,
subscriber mutation, notification send or recurring cost was introduced.

## Operations and review delivery

- OPS-001 authoritative evidence at `43a86e1a4a5ad5dc7c9fa23a47f34e072ca872af` reports 72.5 hours, 435/435 healthy delivery slots, zero missing/unhealthy slots, 19.9667-minute longest interval and zero failed health samples. Workflow evidence separately records 442 successes, 2 failures and 1 in-progress run, with 432 successful-run slots. The two failures were isolated to optional webcam dependency installation (`packages.microsoft.com` HTTP 403 during `apt-get update`), not data-delivery slots. Status is `review_required`; no automatic or owner acceptance was performed.
- FCST-002 remains template-only and approval-gated: 2 forecasts, 139
  observations, 278 candidate comparisons and 0 eligible pairs; no schedules,
  credentials or infrastructure were provisioned.
- The targeted candidate contains 77 assembled files / 26,996,674 bytes;
  79 files / 29,945,964 bytes including 3 local screenshots. It has 56
  manifest datasets and candidate metadata SHA-256
  `0325da3637365a70422c09c633a3d371665053f984be10e220613a0b88b261e5`.
- The only authorized HTTPS portal still returns
  `ERR_TUNNEL_CONNECTION_FAILED`; physical iPhone review remains open.

## Remaining gates

Exact HTTPS review, physical iPhone acceptance, continuous bathymetry/common
datum/sensor tie/spatial validation, OPS/notification gates and separate owner
release authorization remain open. Targeted engineering QA is closed for the
verified scope; no merge or production release is authorized by this checkpoint.

## Consolidated Extension V/VI release checkpoint

- Implementation checkpoint `38fd0c37d713b64f94dfd94466803da64f67207a` is
  published. Candidate `sacocast-campaign8-38fd0c37d713` is a clean,
  development-only static artifact with 58 hashed datasets; the independent
  qualifier passed. The rebuilt artifact is 79 assembled files / 27,008,332
  bytes, or 82 files / 31,478,301 bytes with three local screenshots under
  `work/campaign8-final-38fd0c3/screenshots/`; prior 77/79 counts and the old
  screenshot path are historical and superseded.
- Corrected Extension V source `e738631d0578254ab79b61042050bd6723af8bc4`
  and handoff `2daf200486ed6dd52ad6907f8de45906d4459d95` are consumed through
  a compact research-only manifest: 76 segments, 30 named roads and 7,231.82 m
  centerline, preserving HAT/HAT+1.6/HAT+3.9 distinctions and no hazard,
  closure, pavement or notification inference.
- Extension VI products are consumed from actual branch head
  `45a5c8ff996d06f0812d30bbb1289a67d60d1dec`; the handoff-declared
  `2daf200486ed6dd52ad6907f8de45906d4459d95` mismatch is retained visibly as
  a correction gate. Native NAVD88, NOAA `Mean Low Water`, the provisional
  `-3.68 ft` snapshot, 2018 event anchors, 361 AOI footprints, Ferry Rd MCP 297
  and the empty critical-building query are displayed with source semantics.
- Independent QA passed 381 Python and 273 Node/Worker tests, candidate
  qualification, GIS/roadway/research-gallery smoke and the integrated science
  panel at 390/1440 CSS px on Chromium 156. The full validator reached the
  genuine remote-tile limit (18 requested, 0 loaded, blankFraction 0.9871)
  after deterministic and accessible-fallback stages passed.
- OPS successor evidence is review-only: 434/434 healthy observed slots, but
  two webcam publication failures and one in-progress run require owner review;
  the cohort does not qualify the isolated candidate. HTTPS transport,
  physical Safari/Home Screen/VoiceOver and production authorization remain
  owner-controlled gates.

## Extension VII advanced coastal intelligence checkpoint

- Implementation/test checkpoint: `9f1e77041e4cbff886953a52755dbb81a52563a3`; candidate `sacocast-campaign8-9f1e77041e4c` qualified with 65 datasets. The source tree remained clean and the assembled artifact includes the Extension VII consumer plus five exact producer result files and the source manifest.
- Candidate publication id is `49fa6cd3b22f16a1`; `data/publication-manifest.json` is 19,406 bytes with SHA-256 `33fc999961e336e6fe648424015608b85238ec4ca9a6be899e723acd6db083ed`; review metadata is 2,389 bytes with SHA-256 `d45cbe00fb907d1781d04dcb3102f7620ce324b9c2596d05946c5dace07d424e`.
- SCI-002 Extension VII is consumed from `53de6e622415fa63e7f90763d70ce465719b86b5`, with producer basis `1878e165295329eb4cfe5d2567b1bd14fd0f0889`. Local consumer hashes and byte counts match the published compact files; raw NOAA, USGS, NDBC, NWS, MGS and restricted ArcGIS responses remain private or source-restricted.
- The Science view now provides a mobile-first selectable six-window atlas. Portland remains station-scoped MLLW with 12/13/14 ft thresholds, same-timestamp departures and explicit coverage/gap fields; Camp Ellis remains native NAVD88 and is never converted. The reconciled prior inventory remains 98 episodes and 54 clusters, not 98 independently validated impacts.
- The panel adds offshore NDBC 44007 wave context with QC code counts, a zero-eligible forecast-pair gate, hypothetical 238-piece/224-node roadway network sensitivity, 361 exact-AOI building attributes and terrain structural/uncertainty controls. None is a closure, route, flood, damage, safety, runup or forecast-skill claim; null minimum-detectable-change remains null.
- Deterministic qualification passed 390 Python and 273 Node/Worker tests. Extension VII, Extension V/VI, roadway-QC and research browser smoke passed at 390/1440 CSS px on managed Chromium. Extension VIII has no qualified published handoff in the latest register and was not fabricated.
- The known legacy external map-tile limitation remains separate: 18 requested, 0 loaded, blank fraction 0.9871. HTTPS owner transport still returns `ERR_TUNNEL_CONNECTION_FAILED`; physical Safari/Home Screen/VoiceOver and release authorization remain open.

## Owner-directed full-backlog E0–E8 checkpoint

- Implementation checkpoint `ba6a26de278126bd8967a25dd12c7cd727b95844` is
  published on `implementation/coastal-platform-campaign-8`. The clean
  candidate is `sacocast-campaign8-ba6a26de2781`, with 73 manifest datasets,
  assembled artifact size 27,167,483 bytes and publication-manifest SHA-256
  `e1b7a14758985e18a658aa29b7e2f964ce138223ed897542c4538bd71d6fb0de`.
- SCI-002 Extension VIII is consumed from immutable source checkpoint
  `7406a92a184c76f938e70476ee16dcbd0541d2be`. The candidate carries exact
  byte/SHA-256 metadata for the archive atlas, 98-row event CSV, cross-station
  qualification, road topology, building/protective inventory, gate matrix and
  source manifest. The Evidence Ledger provides searchable date/value/category
  filtering and episode detail; Science provides native-datum, topology and
  exact-geometry controls. All outputs remain research-only.
- Independent candidate qualification now verifies Extension VIII checkpoint,
  every declared product byte/hash, the 98-row catalogue, research-only status
  and the explicit no-flood/closure/damage/safety restriction. It passed with
  zero failures. The prior qualifier omission was fixed before this candidate.
- Focused Extension VIII tests passed, full Python discovery passed 394 tests,
  combined Node/Worker/platform test command passed 273 tests, and Extension
  V/VI/VII/VIII, roadway-QC and research browser smokes passed at 390/1440 CSS
  px. Responsive performance evidence recorded 390px no-overflow, 1,859 DOM
  nodes for the 98-row ledger, 4,860,012 transferred resource bytes and
  27,167,483 assembled artifact bytes; these are measurements, not release
  targets.
- The prescribed validator passed deterministic tests, syntax, artifact checks
  and accessible map fallback, then reached the genuine provider limitation:
  `map_smoke` requested 18 tiles and loaded 0 with `blankFraction 0.9871`.
  This remains a QA applicability/review gate, not a fabricated pass.
- E4/E5 notification implementation was independently requalified through the
  existing 273-test contract suite: origin and credential isolation, bounded
  payloads, idempotent lifecycle, retries/expiry, quiet-hour/DST controls,
  migration safety and research/stale fail-closed gates passed. No live
  Worker/D1, credential, subscriber or push state was changed. E8 remains a
  reserve only until a concrete new defect is identified.
- OPS-001 remains review-only on the latest register: 74.16 hours, 445/445
  healthy slots, zero missing/unhealthy, 452 successful workflows, 2 failures,
  1 queued and 442 successful-run slots. Both failures remain the diagnosed
  optional webcam apt HTTP 403; no automatic acceptance occurred.

The exact HTTPS owner preview remains unavailable (`ERR_TUNNEL_CONNECTION_FAILED`)
and physical Safari/Home Screen/VoiceOver acceptance remains open. No merge,
deployment, production mutation or release authorization was performed.

## Integrated notification and full-backlog reconciliation

The superseding code checkpoint is `c14a3483e4261afd227bbf5cb5b456bb0736ddbe`;
the separate recovery/state checkpoint is recorded in `PROJECT_STATE.json`.
NOTIFY-002 is published on `implementation/coastal-platform-notification-ux`
at `736ff01`, and NOTIFY-003 is published on
`implementation/coastal-platform-notification-backend` at `d1b9181`.
Both branches remain separately owned and are integrated into the assigned
candidate only after their focused tests passed.

The root Alerts form now includes configurable quiet hours, an explicit
`America/New_York` DST-aware timezone, and critical-hazard override behavior.
The backend persists and reads the canonical preference shape, supports the
pre-migration JSON fallback and additive migration `0007`, suppresses queued
events and thresholds without losing retryability, and bypasses quiet hours
only for explicitly qualified critical hazards when enabled. UX qualification
passed 7/7 focused tests; the integrated Worker suite passed 134/134 and the
repository-wide Node suite passed 283/283. No real subscription, provider,
credential, Worker/D1 migration or notification was used.

The sanitized SCI-002 full-backlog handoff at
`68d683ce810b4828d82942caa10f7c523ffc58bf` is consumed through 19 exact
byte/hash-bound compact research products. The candidate exposes an
archive-to-gate evidence explorer for historical episodes, native-datum
cross-station results, terrain/road-network context, infrastructure geometry,
synthetic physics and forecast-gate controls. It reports 98 episodes, 54
descriptive clusters, 921,179 qualified archive rows and zero eligible
forecast pairs; no production or operational inference is enabled.

The rebuilt candidate from the integrated code is
`sacocast-campaign8-c14a3483e426` with 91 datasets and a passing independent
qualifier. The full validator passed 394 Python and 283 Node/Worker tests,
syntax, artifact, fallback and browser stages; the isolated legacy map check
still records the genuine external result of 18 requested / 0 loaded tiles and
blank fraction 0.9871. Exact HTTPS owner rendering remains unavailable with
`ERR_TUNNEL_CONNECTION_FAILED`; physical iPhone Safari/Home Screen/VoiceOver,
NOTIFY-004/005, OPS-001 acceptance, scientific maturity and production
authorization remain open.

## Final candidate independent-readiness continuation

The final local candidate `sacocast-campaign8-3f0626762bf4`, built from
checkpoint `3f0626762bf4f8e39a02f7c1f8cd9c672b741846`, incorporates SCI-002
continuation checkpoint
`36c268fe7f52c8b484ed7a73f936db455f106057` through exact handoff/manifest
copies and `data/research/sci-002-full-backlog/continuation-consumer.json`.
The mobile-first Science panel exposes benchmark, terrain and gate focus
controls for the 95-record NDBC storm-window benchmark, 446/361 building
query/AOI counts, roadway alignment examples, and NOAA ENC/USGS/flowline
coverage. It keeps raw-QC and missingness limitations, the 0.17 m derivative
discrepancy, Island View Avenue versus Street, and bathymetry/common-datum/
validation/dynamic-model gates visible. Nothing is eligible for alerts,
forecasts, closures, routes, property or production use.

Independent qualification passed: 399 Python tests, 283
Node/Worker tests, 5 continuation tests, and a 93-dataset candidate
qualifier. Responsive smoke passed at 320/375/390/430/768/1440 CSS px;
Extension VIII, research-gallery, notification UI and continuation interaction
checks passed. This remains a local nonproduction review candidate.

Owner acceptance remains required for exact HTTPS rendering, physical
Safari/Home Screen/VoiceOver, NOTIFY-004/005, OPS-001 and scientific maturity.
The configured route still fails `ERR_TUNNEL_CONNECTION_FAILED` (HTTP 403
tunnel refusal). No merge, deployment, live Worker/D1 or subscriber/push
mutation, recurring cost or production authorization was introduced.

## Targeted continuation v1.0 — Island View Street derivative identity

ENG-009 targeted continuation v1.0 was completed on the assigned branch from
engineering baseline `2b3010a38b15806b8fadbb61ba302fa2b5fa7190`, using only
immutable SCI-002 source `9cf8348035369f4a9499f7f269b07186f9601614`. The five
authorized source assets were copied byte-for-byte into the candidate research
continuation directory and are recorded in the consumer manifest:

- `ROAD-DERIVATIVE-IDENTITY-HANDOFF.md`: 3,580 bytes,
  SHA-256 `4b27369ffd4a366730edb3d98bd7bbe5da28d09bdccb85d0ab64680591483f48`.
- `island-view-street-derivative-identity.json`: 4,893 bytes,
  SHA-256 `5ef074ca6387e4294e49263e957134be9f9a35d394321a8cd95ee889e9819936`.
- `island-view-street-longitudinal-profile.csv`: 10,377 bytes,
  SHA-256 `52c0b2c19411d41c1a6da8ffdd520e2f300ec08a41bdd8470124c268b015d1f4`.
- `island-view-street-longitudinal-profile.png`: 128,032 bytes,
  SHA-256 `2527d57dc17002dfaa2c0910d9ac6443007e9ff34518b777d6b09386190a15b4`.
- `island-view-street-verified-locations-map.png`: 109,878 bytes,
  SHA-256 `68fa999a56f69e92cdfd3874d3fb023d7ab7fea0adbe959696547b48f7ab07de`.

The research-only consumer identifies Island View Street / E911 OBJECTID
103539 in EPSG:26919, preserves the 115-row monotonic NW profile and its
3.539999962 m native minimum versus the 3.710000038 m published derivative,
and discloses the recomputed 107.170041674 m cell-center and 107.228342337 m
centerline-sample distances. The Atlas renders the labelled measurements,
chainage roles, two authorized visuals and fail-closed research restrictions;
no pavement, closure, flood, routing, alert or unique-minimum claim is made.

The code checkpoint is `ec1a8531e526a4225ba12032fdc5bf89a40852c9`, published
to `origin/implementation/coastal-platform-campaign-8`. The clean candidate is
`sacocast-campaign8-ec1a8531e526` with 96 datasets;
`data/publication-manifest.json` SHA-256 is
`b478b4e2860f4d313ae9432a1a3a6ef9ec387478640e4f9b6274cbc31cc6b20a` and
`data/review-candidate.json` SHA-256 is
`8cf9f2d2b23f10632e1324c467faa2060071dd1c08073cde9af2500a9512440d`.

Verification completed: 402 Python tests, 283 Node/Worker tests, 3 focused
Island View tests, syntax/compile checks, exact source/candidate validator and
candidate qualifier all passed. Island View identity, roadway-QC and final
readiness browser smokes passed at 320/375/390/430/768/1440 CSS px using the
explicit `/usr/bin/chromium` 156.0.8078.79 fallback because the managed
Playwright cache was absent. The full validator reached the unchanged real
external map gate: 18 tiles requested, 0 loaded, blankFraction 0.9871.

The separate durable state checkpoint records the same evidence. Remaining
gates are exact authorized HTTPS owner preview, physical Safari/Home
Screen/VoiceOver, NOTIFY-004/005, OPS-001 acceptance, scientific
maturity/rights, pavement/operational review and release authorization. No
main, production service, deployment, notification, paid service or recurring
cost was changed.

## Targeted continuation v1.1 — Island View Street failure handling

This bounded rework started from published v1.0 checkpoint
`e0c7b6163e811236593b56c37e00152ab553fe1c` and preserved immutable SCI-002
source `9cf8348035369f4a9499f7f269b07186f9601614` and all five source blobs.
The code checkpoint is `8270ca3b70a77de0a32db0ef356b52c1be14b0fe`, published
fast-forward to `origin/implementation/coastal-platform-campaign-8`.

The consumer now independently pins the expected paths, Git blob SHAs, byte
counts and SHA-256 values rather than trusting self-declared metadata. It
rejects wrong road/OBJECTID/CRS, wrong NAVD88/no-conversion datum, reversed
chainage direction, malformed or unexpected 115-row profiles, swapped or
coincident coordinates, invalid measurement roles, source-code changes,
distance mismatches and asserted production eligibility. The browser refuses
invalid current data and invalid last-known-good carryover before rendering;
image evidence must load, decode and expose positive natural dimensions before
the measurement table is shown. Existing Avenue/Eagle and roadway-QC panels
remain unchanged.

The clean candidate is `sacocast-campaign8-8270ca3b70a7` with 96 datasets.
`data/publication-manifest.json` SHA-256:
`6943b28dd288edbf89ce13951238d164de7d7409b92fb393009002db5c203dc3`.
`data/review-candidate.json` SHA-256:
`36ec21fa5e1fc4625fb60320a9cf8effb30c220561de1faa56469fc15f24a96f`.

Evidence: `python3 -m unittest discover -s tests -q` passed 403 tests;
Node/Worker passed 283; the focused Island View suite passed 4/4 and covered
12 registered invalid-input fixtures (missing consumer/profile/image, corrupt
bytes, malformed metadata, wrong road/datum, swapped coordinates/direction,
unexpected chainage/row count and asserted production eligibility). The exact
validator and candidate qualifier passed. Browser evidence used explicit
Chromium 156.0.8078.79 because the managed Playwright cache was absent:
both PNGs loaded, decoded and had positive natural dimensions at
320/375/390/430/768/1440 CSS px; invalid-LKG and corrupt-image cases produced
an unavailable panel with no table; roadway-QC and final-readiness smokes also
passed.

The prescribed full validator still retains the unchanged external map result
of 18 requested / 0 loaded tiles and blankFraction 0.9871. HTTPS owner preview,
physical Safari/Home Screen/VoiceOver, notification, OPS, scientific/pavement
and production gates remain separate and open. No production, notification,
permission, cost, main-branch or release state changed.

## Targeted continuation v1.2 — Island View Street integrity authentication

This final bounded integrity correction started from engineering HEAD
`a1a929b65dca4944baf2a2bb095ca5efba89c0d8` and preserved immutable SCI-002
source `9cf8348035369f4a9499f7f269b07186f9601614`. The isolated baseline
reproduced both independent review failures: a structurally valid but altered
cached consumer rendered a wrong `99.000000000 m` value as verified when the
current files were unavailable, and a substituted but decodable profile PNG
was accepted with the map's wrong `1601x526` dimensions.

The implementation checkpoint is `cf21942f60d77042335eb0349344a00fa69c8bff`,
published fast-forward to `origin/implementation/coastal-platform-campaign-8`.
Current and cached consumer/profile data now require exact manifest evidence,
raw-byte length and SHA-256 matches against independent pins. The browser
independently validates every displayed field: both minima, metres/feet,
coordinates, cell-center and centerline distances, both chainage directions,
offsets, source role/code and the tied native minima. Both image response
payloads must match independent byte/SHA-256 pins and decode to the expected
map `1601x526` and profile `1781x882` before the verified panel can render.
Older roadway panels remain unchanged.

The clean candidate is `sacocast-campaign8-cf21942f60d7` with 99 manifest
datasets, publication id `09c54506d7dfca8d`, and 27,838,685 bytes. Manifest
SHA-256 is `2b346a69bb7530f77628d75264875910bc79ec9a34a009a9f6a440cbdd7b835a`;
review-candidate SHA-256 is
`da5a319d97dafb45ec06cb252710c812c255f0f0acf579ab2bb9c35aa2cba565`.

Actual evidence:

- `python3 -m unittest discover -s tests -q`: 403 passed.
- `node --test tests/*.test.mjs`: 283 passed.
- Focused Island View validator suite: 4 passed, with 14 deterministic
  invalid-input classes including wrong numerical consumer/profile readings.
- Candidate qualifier, exact five-artifact validator, syntax, compile and
  diff checks passed.
- Positive browser identity smoke passed at 320/375/390/430/768/1440 CSS px.
- Negative browser smoke passed for missing manifest, invalid LKG, wrong cached
  readings, corrupt PNG and substituted decodable PNG; no measurement table
  rendered in any case.
- Roadway-QC and final-readiness browser smokes passed on the exact candidate.

The prescribed full validator passed deterministic Python/Node, artifact,
syntax and accessible map-fallback stages, then retained the known external
map result: 18 requested, 0 loaded, `blankFraction=0.9871`. Managed Playwright
was unavailable, so browser evidence used explicit Chromium
`/usr/bin/chromium` 156.0.8078.79. HTTPS owner preview, physical Safari/
Home Screen/VoiceOver, NOTIFY-004/005, OPS, scientific/pavement and release
authorization gates remain open. No main, production, notification,
permission, cost, PR or release state changed.

## Targeted continuation v1.3 — exact displayed-image byte integrity

ENG-009 Phase 2 v1.3 started from entry HEAD `0ca8f7f2570a46534b0543b78fd526d8b0b04b12`, preserving code candidate `cf21942f60d77042335eb0349344a00fa69c8bff` and immutable SCI-002 source `9cf8348035369f4a9499f7f269b07186f9601614`. The implementation checkpoint is `1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a`.

The v1.2 defect was reproduced in a controlled browser route using visually distinct, same-dimension synthetic PNGs: the old code made separate image and fetch requests, displayed the substituted image bytes, and authenticated different fetch bytes. The correction fetches each pinned PNG once, checks response status, exact byte count and SHA-256, decodes the same authenticated Blob at the pinned dimensions, and only then inserts its Blob URL into visible DOM. Pending, invalid, stale-generation, split-response and decode-failure states contain no image or measurement table. Blob URLs are retained across Atlas rerenders/navigation, revoked on replacement/invalidation/non-persisted pagehide, and stale asynchronous results cannot activate.

The clean candidate is `sacocast-campaign8-1f3e724c6da1` with 99 datasets and a passing independent qualifier. Publication manifest SHA-256 is `8a75c7ffa20766212775004541aec15852760e63a3121ced2e89df6000aa4851`; review-candidate SHA-256 is `f25b9572b00b4f0b0a0fd07051e8c75fe8ebf5cb2f75e67c3961f91eb0c9a6c7`.

Actual evidence is recorded in `docs/campaign-8/evidence/PHASE2-IMAGE-INTEGRITY.json`. Python discovery passed 403 tests; Node/Worker passed 283; the focused identity validator passed 4 tests covering 14 invalid-input classes; candidate qualification, syntax, compile, artifact verification, controlled split-response/LKG/lifecycle browser checks, six-width identity smoke, prior failure smoke, roadway-QC smoke, research smoke and Extension V/VI smoke passed. A 1440 CSS-pixel screenshot from the exact candidate was captured and SHA-256 recorded in the evidence file.

The prescribed unchanged remote-tile stage was not repeated: its prior real result remains 18 requested / 0 loaded with `blankFraction=0.9871`. The pinned managed Playwright cache was absent, so the repository-supported explicit `/usr/bin/chromium` 156.0.8078.79 path was used and reported. Legacy source-root responsive and EastCast fixture smokes were attempted but timed out on their pre-existing ferry-archive/snapshot fixture waits; the image-only change did not touch those paths. Push UI passed. Exact HTTPS owner preview, physical Safari/Home Screen/VoiceOver, OPS, NOTIFY-004/005, scientific maturity, independent review and release authorization remain open. No production state changed.
