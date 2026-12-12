# ENG-007 integrated qualification

This record separates developer evidence from independent QA and records the
remaining release gates.

| Area | ENG-007 result |
| --- | --- |
| Platform artifact | Offline build, manifest/hash closure, PWA assets and responsive smoke remain tested at 320/375/390/430/768/1440 CSS px using repository-managed Chromium emulation |
| Eastern Time | Shared formatter covers winter/summer, spring/fall DST boundaries, UTC date rollover, invalid values and a caller/device timezone override |
| Notification backend | Existing Worker/D1 test surface retained; NOTIFY-003 metadata/freshness/maturity contract and Eastern threshold text qualify locally; no live enrollment or push |
| SCI-002 | Static MGS NSS handoff consumed as research-only; no scientific gate promoted |
| GIS-005 | All 27 compact artifacts rehashed locally; exact private AOI source materialization remains blocked and visible |
| QA-001 | Independent branch remains `release_blocked`; its report is consumed without relabeling developer tests as independent QA |

The latest independent QA checkpoint is `885340b1a93e35599d052283d6334b180b29f1e7`:
its harness passed artifact verification and core browser surfaces but retained
19 static P1 findings, external map tile failure and EastCast initialization
timeout. ENG-007 does not rewrite or duplicate that harness. Physical iPhone,
VoiceOver, locked-device delivery, OPS-001, production verification and owner
authorization remain separate gates.

