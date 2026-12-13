# ENG-009 Campaign VIII owner report

Status: consolidated Campaign VIII engineering qualification complete; production and owner gates open.

The assigned branch begins at the verified ENG-008 checkpoint and consumes the
SCI-002 incremental handoff without repeating scientific acquisition. GIS
lineage, compact derivative integrity, explicit research fixture behavior,
legacy compatibility and version-aware candidate qualification are implemented.

## Targeted continuation checkpoint

- Code checkpoint: `8446935b4ad2f955b27388d85f0e8a2c09f959ea`
- Candidate: `sacocast-campaign8-8446935b4ad2`; clean-tree build and qualifier passed with 56 hashed datasets.
- Added a bounded accessible map fallback that exposes local camera, shoreline and official-alert semantics when remote basemap tiles fail; it does not mask the remote-tile limitation or infer unsupported hazard geometry.
- Added notification `validFrom`/`validTo` enforcement with malformed, not-started and expired-window regressions. Candidate builds now fail closed when the source tree is dirty.
- Exact rebuilt candidate research and roadway-QC browser smoke passed at 390/1440 CSS px. The integrated validator passed 379 Python and 273 Node/Worker tests, artifact checks, fallback smoke and syntax stages, then stopped at the known real-tile assertion: 18 requested, 0 loaded, blank fraction 0.9871.
- No production, Worker/D1, subscriber, notification, schedule or recurring-cost state changed.

## Verified consolidated checkpoint

- Prior consolidated code checkpoint: `88d3487eb63a99a01b0cf3abd5256111d6265b22`
- Prior candidate: `sacocast-campaign8-88d3487eb63a`; qualifier passed with 56 hashed datasets.
- GIS-005: 27/27 artifacts and 25,445,058 bytes hash-verified; upstream product suite 3/3 passed; stale road CSV repaired.
- SCI-002 Extension II: exact checkpoint `c15348a97ae20ce9b26c8fe467e16b3ea2401650`; 41 event segments, 1,318 descriptive comparisons, 0 qualified change cells. Extension III `f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6` was consumed; Extension IV `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40` is qualified; Extension V is not published on the verified science branch.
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

- OPS-001 read-only evidence reports 427/427 healthy slots and 0 missing or
  unhealthy samples, but the cohort remains `collecting_not_accepted` and was
  not accepted by elapsed time.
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
