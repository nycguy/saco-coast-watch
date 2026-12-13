# ENG-009 resume record

Branch: `implementation/coastal-platform-campaign-8`  
Baseline: `bc9aafd6f2209559595533931f728120e2d6bc1c`  
SCI-002 handoff: `71180294d32fba2334d637ac956296ea2e8b0f03`
SCI-002 Extension II: `c15348a97ae20ce9b26c8fe467e16b3ea2401650`
SCI-002 Extension III: `f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6`
SCI-002 Extension IV: `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40`
SCI-002 Extension V: not published on the verified science branch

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

## Targeted continuation checkpoint

- Code checkpoint `8446935b4ad2f955b27388d85f0e8a2c09f959ea` is published on the assigned branch.
- Clean candidate `sacocast-campaign8-8446935b4ad2` qualified with 56 datasets; exact research and roadway-QC browser smoke passed at 390/1440 CSS px.
- Accessible basemap-failure fallback passed with tile requests intentionally aborted; the real-tile validator still records 18 requested, 0 loaded and blankFraction 0.9871, so remote tile availability is not falsely marked passed.
- Notification validity-window gates and dirty-tree candidate enforcement are regression-tested. Extension V remains unavailable and is not inferred; OPS/FCST, owner HTTPS and physical Safari gates remain open.

## Next action

Owner opens the exact HTTPS candidate when available and completes physical
Safari/Home Screen/VoiceOver review plus the remaining scientific, QA, OPS and
notification gates. Do not merge or deploy.
