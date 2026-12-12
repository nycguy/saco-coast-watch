# ENG-009 Campaign VIII owner report

Status: targeted engineering qualification complete; production and owner gates open.

The assigned branch begins at the verified ENG-008 checkpoint and consumes the
SCI-002 incremental handoff without repeating scientific acquisition. GIS
lineage, compact derivative integrity, explicit research fixture behavior,
legacy compatibility and version-aware candidate qualification are implemented.

## Verified targeted checkpoint

- Code checkpoint: `ed746c153f3d93b8594730ff8cc6f755a7936b3f`
- Candidate: `sacocast-campaign8-ed746c153f3d`; qualifier passed with 54 hashed datasets.
- GIS-005: 27/27 artifacts and 25,445,058 bytes hash-verified; upstream product suite 3/3 passed; stale road CSV repaired.
- SCI-002 Extension II: exact checkpoint `c15348a97ae20ce9b26c8fe467e16b3ea2401650`; 41 event segments, 1,318 descriptive comparisons, 0 qualified change cells.
- Tests: 361 Python; 272 Node/Worker controls; syntax and JSON checks passed.
- Exact-candidate research gallery smoke passed at 390/1440 CSS px; screenshot: `docs/campaign-8/review-screenshots/campaign-8-research-1440.png`.
- Prescribed full validator rerun passed 361 Python, 272 Node, syntax and assembled-artifact checks, then stopped at the known legacy remote-tile gate: 0/18 tiles loaded, blank fraction 0.9871.
- Configured HTTPS retrieval again returned `ERR_TUNNEL_CONNECTION_FAILED`; physical Safari/Home Screen/VoiceOver remains unverified.

The candidate is development-only. No production deployment, Worker/D1 change,
subscriber mutation, notification send or recurring cost was introduced.

## Remaining gates

Exact HTTPS review, physical iPhone acceptance, continuous bathymetry/common
datum/sensor tie/spatial validation, OPS/notification gates and separate owner
release authorization remain open. Targeted engineering QA is closed for the
verified scope; no merge or production release is authorized by this checkpoint.
