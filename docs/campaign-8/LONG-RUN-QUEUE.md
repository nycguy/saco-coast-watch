# ENG-009 Campaign VIII durable execution queue

Updated 2026-12-13 UTC during owner-directed E0–E8 campaign. This queue is the restart point; verified packages must not be repeated.

| ID | Status | Evidence / files | Next action |
|---|---|---|---|
| E0 | tested | Recovered `fa9a216`; plan `b39c987`; branch and production protections verified. | Continue package closure without resetting prior work. |
| E1 | tested | SCI-002 Extension VIII pinned at `7406a92`; consumer and compact products added; searchable 98-event catalogue and integrated science controls implemented. Focused tests and browser smoke green. | Retain exact source/hash restrictions. |
| E2 | tested_with_external_tile_gate | Existing GIS-005/V–VII consumers remain qualified; VIII topology and exact building scenario data integrated; 145 roadway values remain research-only. | Live remote tiles remain 0/18; accessible local fallback is the accepted behavior. |
| E3 | tested | Signal Board, Outlook, legacy routes and PWA shell retained; full browser and responsive checks show no overflow at 390/1440. | Owner device review remains separate. |
| E4 | published_integrated_nonproduction | NOTIFY-002 UX branch `736ff01` is published and integrated. Root Alerts has quiet hours, timezone and critical override controls; 7 focused tests passed. | No real permission/enrollment/push without owner gate; NOTIFY-004 remains open. |
| E5 | published_integrated_local_only | NOTIFY-003 backend branch `d1b9181` is published and integrated. API ownership/readback, DST-safe quiet hours, retryable suppression, critical behavior, fallback and additive migration `0007` passed 134 Worker tests. | No live Worker/D1, credentials or push state authorized. |
| E6 | tested_with_external_tile_gate | Full 394 Python/283 Node tests, syntax, artifact closure, notification contracts, fallback and performance measurements passed; map provider loaded 0/18. | Keep the external limitation explicit; no repeated provider retries. |
| E7 | qualified | Superseding candidate `sacocast-campaign8-c14a3483e426` is a clean 91-dataset artifact; independent qualifier and browser smokes passed. | Owner exact HTTPS and physical Safari/Home Screen/VoiceOver review. |
| E8 | reserve | No reserve chosen until E2–E7 expose a concrete new defect. | Choose highest-value tested deficit only. |

## Restart command

```bash
git fetch origin implementation/coastal-platform-campaign-8:refs/remotes/origin/implementation-coastal-platform-campaign-8
git switch implementation/coastal-platform-campaign-8
git log --oneline -6
```

## Guardrails

No merge to `main`, production deploy, Worker/D1 mutation, real subscriber/push delivery, schedule change, paid service, private raw archive publication, threshold transfer, flood/closure/damage/forecast-skill claim, or change to the established deployment order.
