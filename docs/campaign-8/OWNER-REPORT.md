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
