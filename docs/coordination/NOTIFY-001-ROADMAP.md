# NOTIFY-001 implementation and dependency roadmap

## Work that can proceed now

These workstreams do not require advanced flood, wave or infrastructure modeling to begin:

- Install education, manifest validation, standalone layout and icon/branding audit.
- Notification settings information architecture and permission-state design.
- Backend contract tests using synthetic/fixture event records explicitly marked nonoperational.
- Subscription privacy, credential, preference and deletion threat modeling.
- Event lifecycle/deduplication test harness.
- Worker/D1 free-tier measurement and bounded-load qualification.
- Deep-link route contract and current-data refresh behavior.
- Browser artifact checks and physical-iPhone test protocol.

## Scientific dependencies

The following notification classes remain gated until their source/model assignments pass:

| Notification class | Required qualification |
|---|---|
| Official NWS alert | LIVE-001 source qualification and operational feed freshness |
| Portland observed/forecast water threshold | Existing Portland threshold contract, FCST-001/FCST-002 evidence and current source freshness |
| Camp Ellis/local datum-based threshold | SCI-001/GIS-004 datum resolution; no Portland threshold reuse |
| Nearshore wave/splashover | WAVE-001 and relevant source/geometry qualification |
| Flood-model prediction | IMPACT-002 plus calibrated/independently validated model gate |
| Road/property/infrastructure impact | EXPOSURE-001 plus qualified model/impact evidence |
| Multi-location alerting | Location-specific source and threshold contracts, not merely UI profiles |

## Subsequent assignments

### NOTIFY-002: PWA install and notification UX implementation

Branch: `implementation/coastal-platform-notification-ux`  
Depends on: `UX-004`, `NOTIFY-001`  
Deliver: isolated, nonproduction implementation of install education, Monitor settings, permission states, preference controls, test/delete flows, deep-link route contract and deterministic browser tests. No live subscriber or production mutation.

### NOTIFY-003: Nonproduction notification backend qualification

Branch: `implementation/coastal-platform-notification-backend`  
Depends on: `NOTIFY-001`, `LIVE-001`, `FCST-002`  
Deliver: bounded Worker/D1 contract, migration review, source adapters, event lifecycle/deduplication, queue/retry/expiry handling, security tests, free-tier load measurements and synthetic event fixtures. No production deployment or real notification unless separately authorized.

### NOTIFY-004: Integrated PWA/Web Push release qualification

Branch: `research/coastal-platform-release-qualification`  
Depends on: `NOTIFY-002`, `NOTIFY-003`, `QA-001`  
Deliver: assembled artifact verification, browser desktop/mobile tests, security review, source-role tests, deployment rehearsal and owner-ready physical-iPhone protocol. No production release.

### NOTIFY-005: Production notification qualification and physical-device acceptance

Branch: `ops-validation`  
Depends on: `NOTIFY-004`, `OPS-001` and explicit owner deployment authorization  
Deliver: guarded production rollout, live manifest/service-worker checks, controlled owner-device test, closed/locked delivery, deep-link, preferences and disable/delete evidence. Do not send a test to any device that the owner has not explicitly placed under test control.

## Release sequencing

1. Complete NOTIFY-002 and NOTIFY-003 independently.
2. Review their reports against scientific and production restrictions.
3. Run NOTIFY-004 without merging to `main` or changing production subscribers/schedules.
4. Obtain explicit owner authorization for any production Worker/D1 or Pages change.
5. Run NOTIFY-005 with a named owner-controlled physical device and preserve rollback evidence.
6. Only after all gates pass may a separate production implementation assignment change the live application.

