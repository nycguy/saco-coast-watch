# ENG-009 Campaign VIII owner report

Status: roadway-QC consumer qualification complete; production and owner gates open.

The assigned branch begins at the verified ENG-008 checkpoint and consumes the
SCI-002 incremental handoff without repeating scientific acquisition. GIS
lineage, compact derivative integrity, explicit research fixture behavior,
legacy compatibility and version-aware candidate qualification are implemented.

## Verified targeted checkpoint

- Code checkpoint: `1f0a38f91ffef7a816a15cf95d5ed923ecb6b8d3`
- Candidate: `sacocast-campaign8-1f0a38f91ffe`; qualifier passed with 55 hashed datasets.
- GIS-005: 27/27 artifacts and 25,445,058 bytes hash-verified; upstream product suite 3/3 passed; stale road CSV repaired.
- SCI-002 Extension II: exact checkpoint `c15348a97ae20ce9b26c8fe467e16b3ea2401650`; 41 event segments, 1,318 descriptive comparisons, 0 qualified change cells.
- Tests: 364 Python; 272 Node/Worker controls; syntax and JSON checks passed.
- Exact-candidate research gallery smoke passed at 390/1440 CSS px; screenshot: `docs/campaign-8/review-screenshots/campaign-8-research-1440.png`.
- Prescribed full validator rerun passed the deterministic Python/Node, syntax and assembled-artifact stages, then stopped in the legacy `tests/map_smoke.py` route before tile assertions because the expected `#coastalToolsDetails` selector was absent. The preceding verified checkpoint independently recorded the known legacy remote-tile limitation: 0/18 tiles loaded, blank fraction 0.9871.
- Configured HTTPS retrieval again returned `ERR_TUNNEL_CONNECTION_FAILED`; physical Safari/Home Screen/VoiceOver remains unverified.

## Roadway QC consumer closure

- Exact SCI-002/GIS-005 handoff `3b171b69d7a2b136b3c35e31d8403ce78c054f6d` was consumed without private archive retrieval.
- The compact consumer audit preserves 145/145 exact composite matches, zero missing samples and NOAA source code 2 precedence for all candidates.
- Eagle Avenue remains `2.680000066757202 m` / `8.792651137654861 ft` NAVD88; Island View Avenue remains `2.9000000953674316 m` / `9.514436008423331 ft` NAVD88.
- The Atlas candidate displays source/date/CRS/units/datum, native nearest-neighbor method, cell-center offsets and explicit `terrain_centerline_candidate`, confirmed `near_intersection` and unsupported `pavement_survey` semantics. Operational use is disabled.
- Roadway consumer smoke and the research gallery passed at 390/1440 CSS px. No local-minima gap-bridging defect was present in the owned consumer path; the fail-closed NoData/no-gap-bridging rule is regression-tested.

The candidate is development-only. No production deployment, Worker/D1 change,
subscriber mutation, notification send or recurring cost was introduced.

## Remaining gates

Exact HTTPS review, physical iPhone acceptance, continuous bathymetry/common
datum/sensor tie/spatial validation, OPS/notification gates and separate owner
release authorization remain open. Targeted engineering QA is closed for the
verified scope; no merge or production release is authorized by this checkpoint.
