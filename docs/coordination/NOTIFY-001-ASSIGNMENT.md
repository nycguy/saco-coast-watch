# NOTIFY-001: PWA installation and coastal intelligence push notification architecture

**Status:** Research checkpoint completed on `ops/project-coordination`  
**Owner environment:** Work/Codex coordination session  
**Production change:** None  
**Decision date:** 2026-12-12

## Assignment

Qualify a zero-recurring-cost, online-first PWA and event-driven Web Push architecture for SacoCast. Inspect current authoritative platform documentation, the existing GitHub Pages application, current service worker/manifest, existing Worker/D1 notification code, current UX-001/UX-002 requirements and project coordination restrictions. Produce an evidence-backed target architecture, alternatives evaluation, event/subscription model, safeguards, test/acceptance framework, implementation assignments and dependency roadmap.

## Findings

1. iPhone Web Push is available to Home Screen web apps on iOS/iPadOS 16.4 and later. Permission must be requested after direct user interaction, not on initial page load. Notifications integrate with Lock Screen, Notification Center, Focus and paired Apple Watch where supported. Apple does not require Apple Developer Program membership for standards-based Web Push.
2. The Web Push path requires a service worker, Notifications API, Push API, VAPID authentication, encrypted payloads and a backend that stores the subscription endpoint and keys. Safari requires a visible notification after a push event; silent background push is not an acceptable SacoCast strategy.
3. GitHub Pages remains appropriate for the static frontend and branded install surface, but GitHub Actions scheduled workflows are best-effort and can be delayed or disabled after repository inactivity. Actions must not be the only time-sensitive notification scheduler.
4. The repository already contains an isolated Worker/D1 notification boundary, VAPID implementation, push-device storage, preference validation, delivery queue, event transition handling, custom threshold support and guarded release procedures. This is an architectural asset, not evidence that the new product requirements are fully accepted in production.
5. Cloudflare Workers/D1 is the closest zero-recurring-cost backend candidate because it is already present, supports HTTP registration endpoints, secrets, scheduled execution and a small relational store. The free plan imposes hard daily/runtime limits, so the implementation must be compact, indexed, bounded and fail-safe.
6. Firebase Cloud Messaging is no-cost for messaging and cross-platform, but would add a new vendor and SDK/service dependency to a standards-based Web Push path that already works with Apple APNs through VAPID. It remains an evaluated alternative, not the target.
7. Supabase is viable for an API/database experiment but adds another hosted control plane and free-plan quota/operational policy. It is not needed while the existing Worker/D1 implementation satisfies the bounded workload.

## Target architecture recommendation

Adopt the following as the implementation target, subject to NOTIFY-002 through NOTIFY-005 qualification and explicit production-release approval:

```text
GitHub Pages static PWA
  ├─ manifest + SacoCast icons + standalone shell
  ├─ minimal versioned service worker
  ├─ explicit permission/enrollment UX
  └─ deep-link and current-data refresh after notification click

Cloudflare Worker, separate from Pages publication
  ├─ registration/preferences/delete/test endpoints
  ├─ VAPID Web Push sender and payload encryption
  ├─ scheduled hazard evaluation and bounded source fetches
  ├─ event lifecycle/deduplication/cooldown policy
  └─ delivery retry and expired-subscription cleanup

Cloudflare D1, private backend store
  ├─ push devices and hashed device credentials
  ├─ normalized preferences and public-location references
  ├─ event state/fingerprints and delivery ledger
  └─ bounded operational health records

GitHub Actions, existing public workflows
  ├─ source acquisition and validated public snapshot publication
  ├─ tests/artifact checks
  └─ optional repository-dispatch backup or data publication trigger
```

The frontend does not poll the Worker for every observation. It consumes the existing validated public data products. The Worker evaluates only the source classes required for notifications, or consumes a validated compact event feed where that reduces duplicate acquisition. The exact split is an implementation decision for NOTIFY-003, not a license to duplicate unqualified scientific processing.

## Non-selection decisions

- Do not move the frontend from GitHub Pages unless a later evidence-based release decision identifies a compelling technical blocker.
- Do not use GitHub Actions cron as the sole scheduler for time-sensitive notifications.
- Do not add FCM, Supabase or another provider merely to obtain a generic push abstraction.
- Do not introduce Cloudflare KV for per-observation writes. D1 is the better fit for relational preferences and lifecycle ledgers; KV may be reconsidered for immutable configuration or carefully measured cache use.
- Do not introduce paid Workers, paid runners, paid notification services, paid APIs or automatic billing fallback.
- Do not build offline synchronization or a comprehensive cached-data store.

## Required implementation gates

NOTIFY-002 must qualify the install, permission and settings UX. NOTIFY-003 must qualify the nonproduction backend contract and hazard evaluation fixtures. NOTIFY-004 must qualify assembled frontend/backend artifacts, security, browser behavior and deterministic event tests. NOTIFY-005 must obtain explicit production authorization and owner-assisted physical-iPhone evidence. Advanced wave, flood-model and infrastructure-impact predictions remain independently gated by WAVE-001, IMPACT-002, EXPOSURE-001, SCI-001 and related scientific records.

## Source register

See [NOTIFY-001-RESEARCH-REPORT.md](NOTIFY-001-RESEARCH-REPORT.md), [NOTIFY-001-INFRASTRUCTURE-EVALUATION.md](NOTIFY-001-INFRASTRUCTURE-EVALUATION.md), [NOTIFY-001-ARCHITECTURE-DECISION.md](NOTIFY-001-ARCHITECTURE-DECISION.md), [NOTIFY-001-DATA-MODEL.md](NOTIFY-001-DATA-MODEL.md), [NOTIFY-001-TEST-ACCEPTANCE.md](NOTIFY-001-TEST-ACCEPTANCE.md) and [NOTIFY-001-ROADMAP.md](NOTIFY-001-ROADMAP.md).

