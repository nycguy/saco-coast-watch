# ENG-007 integrated qualification

This record separates developer evidence from independent QA and records the
remaining release gates.

| Area | ENG-007 result |
| --- | --- |
| Platform artifact | Offline build, manifest/hash closure, PWA assets and responsive smoke remain tested at 320/375/390/430/768/1440 CSS px using repository-managed Chromium emulation |
| Eastern Time | Shared formatter covers winter/summer, spring/fall DST boundaries, UTC date rollover, invalid values and a caller/device timezone override |
| Notification backend | Existing Worker/D1 test surface retained; NOTIFY-003 metadata/freshness/maturity contract and Eastern threshold text qualify locally; no live enrollment or push |
| SCI-002 | Static MGS NSS handoff consumed as research-only; no scientific gate promoted |
| GIS-005 | Candidate-resident GIS material was rehashed locally; the manifest currently has 19 exact matches, one resident road-profile mismatch and seven branch-resident omissions. Exact private AOI materialization remains blocked and visible; no substitute geometry is published. |
| QA-001 | Independent branch remains `release_blocked`; its report is consumed without relabeling developer tests as independent QA |

The latest independent QA checkpoint is `885340b1a93e35599d052283d6334b180b29f1e7`:
its harness passed artifact verification and core browser surfaces but retained
19 static P1 findings, external map tile failure and EastCast initialization
timeout. ENG-007 does not rewrite or duplicate that harness. Physical iPhone,
VoiceOver, locked-device delivery, OPS-001, production verification and owner
authorization remain separate gates.

The Campaign VI-specific static qualification is recorded in
`QA-001-RECONCILIATION.md`. It treats the old QA harness findings as
applicable only where the current artifact still has the same surface: CDN
Leaflet boot and floating Actions references were corrected; the current
platform location registry and online-first push-only worker are not the old
`coastal-intelligence.json`/offline-cache contract and are therefore not
silently reclassified as defects.

