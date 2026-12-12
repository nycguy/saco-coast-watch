# ENG-007 defect and deferral register

| Priority | Item | Treatment |
| --- | --- | --- |
| High | Physical iPhone Home Screen, standalone, locked/closed push, deep link, preference and delete acceptance | Explicitly open; requires owner-controlled device and must not be emulated as complete |
| High | Notification backend enrollment, source evaluation, queue, retry, dedupe and private health | NOTIFY-003 remains separately gated; frontend exposes no backend or secrets |
| High | GIS-005 exact AOI source-materialization reproducibility | Preserved as research-only limitation; no terrain/flood claim added |
| Medium | Independent QA-001 final qualification | Consumed partial report only; developer evidence is not independent QA |
| Medium | Forecast qualification | No eligible independent forecast/observation pairs; no skill claim |
| Medium | OPS-001 72-hour production reliability acceptance | Remains collecting/not accepted; ENG-007 did not alter its cohort |
| Low | Remote basemap/tile availability | Candidate remains vector-first with explicit map fallback; no external tile dependency or false rendering claim |

No defect was fixed by weakening an existing production test or by changing production behavior.
