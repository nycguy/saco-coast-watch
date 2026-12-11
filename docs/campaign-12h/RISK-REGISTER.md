# Campaign risk register

| Risk | Impact | Mitigation | Owner gate |
| --- | --- | --- | --- |
| Active reliability cohort is disturbed | Production trust and acceptance invalidated | No main merge, deployment, schedule, Worker, D1 or notification changes | Mandatory |
| Local candidate conflicts with S2A | Lost validated work or regression | Integrate by conflict-aware merge; run full suite and preserve both feature sets | Required per package |
| Unsupported beach precision | Scientific misrepresentation | Qualitative profiles only until source/model/calibration gates pass | Scientific review |
| Source outage or malformed response | False all-clear or broken dashboard | Optional packs fail closed; retain source state and core publication | Automated tests |
| Historical/forecast provenance is mixed | False event comparison | Preserve roles, hashes, issue/valid times and capture kind | Schema review |
| Free-tier overrun | Recurring cost or service loss | Bounded requests, byte/write/mail/attempt caps and no new paid dependency | Resource review |
| Camera rights unavailable | Unauthorized redistribution | Keep links/context; no extended retention without rights evidence | Owner/source approval |
| Notification fairness or subscriber impact | User harm and production risk | Synthetic rehearsal only; separate Worker gate; preserve identity and budgets | Owner authorization |
| Mobile accessibility regression | Reduced usability | Six-width browser checks plus physical-device follow-up | Release gate |
