# ENG-009 Campaign VIII durable execution queue

Updated 2026-12-13 UTC during owner-directed E0–E8 campaign. This queue is the restart point; verified packages must not be repeated.

| ID | Status | Evidence / files | Next action |
|---|---|---|---|
| E0 | tested | Recovered `fa9a216`; plan `b39c987`; branch and production protections verified. | Continue package closure without resetting prior work. |
| E1 | tested | SCI-002 Extension VIII pinned at `7406a92`; consumer and compact products added; searchable 98-event catalogue and integrated science controls implemented. Focused tests and browser smoke green. | Retain exact source/hash restrictions. |
| E2 | tested_with_external_tile_gate | Existing GIS-005/V–VII consumers remain qualified; VIII topology and exact building scenario data integrated; 145 roadway values remain research-only. | Live remote tiles remain 0/18; accessible local fallback is the accepted behavior. |
| E3 | tested | Signal Board, Outlook, legacy routes and PWA shell retained; full browser and responsive checks show no overflow at 390/1440. | Owner device review remains separate. |
| E4 | independently_qualified_nonproduction | Notification UX is present and nonproduction; registered NOTIFY-002 branch remains absent. Existing controls and PWA contract are covered by the 273-test suite. | No real permission/enrollment/push without owner gate. |
| E5 | independently_qualified_local_only | Backend lifecycle/security contracts pass local synthetic tests for origin/credential isolation, bounded payloads, retry/dedupe, expiry, migration safety and fail-closed sources. | No live Worker/D1, credentials or push state authorized. |
| E6 | tested_with_external_tile_gate | Full Python/Node tests, syntax, artifact closure, fault-injection contracts, fallback and performance measurements passed; map provider loaded 0/18. | Keep the external limitation explicit; no repeated provider retries. |
| E7 | qualified | Candidate `sacocast-campaign8-ba6a26de2781` is a clean 73-dataset artifact; independent qualifier passed; owner package and matrix updated. | Owner exact HTTPS and physical Safari/Home Screen/VoiceOver review. |
| E8 | reserve | No reserve chosen until E2–E7 expose a concrete new defect. | Choose highest-value tested deficit only. |

## Restart command

```bash
git fetch origin implementation/coastal-platform-campaign-8:refs/remotes/origin/implementation-coastal-platform-campaign-8
git switch implementation/coastal-platform-campaign-8
git log --oneline -6
```

## Guardrails

No merge to `main`, production deploy, Worker/D1 mutation, real subscriber/push delivery, schedule change, paid service, private raw archive publication, threshold transfer, flood/closure/damage/forecast-skill claim, or change to the established deployment order.
