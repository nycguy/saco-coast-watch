# ADR: Online-first PWA with separated Web Push backend

**ADR ID:** NOTIFY-001-ADR-001  
**Status:** Recommended target, pending implementation qualification  
**Date:** 2026-12-12  
**Scope:** Next-generation SacoCast platform and later production integration

## Context

SacoCast needs iPhone Home Screen installation and push notifications while the frontend remains a zero-cost GitHub Pages application. Notifications must arrive when the app is closed, operate on traceable coastal intelligence, respect user preferences, protect subscription secrets and not depend on a visitor having the site open. The project has existing Worker/D1 and Web Push implementation work, but the requirements and UX assignments did not previously make online-first behavior authoritative.

## Decision

Keep GitHub Pages as the static PWA host. Use a minimal service worker for push receipt, immediate visible notifications, click/deep-link handling, best-effort badge updates and narrowly scoped versioned shell caching. Use the existing separately guarded Cloudflare Worker/D1 boundary for subscription registration, preferences, scheduled event evaluation, deduplication, delivery queue, retries, expired-subscription cleanup and private operational logs. Use VAPID and standards-based encrypted Web Push directly to browser subscription endpoints. Keep GitHub Actions for validated data acquisition/publication and backup dispatch, never as the sole time-sensitive scheduler.

The frontend does not own private subscription data or VAPID secrets. The service worker never treats cached coastal data as current. Notification clicks open a stable content route and trigger a fresh data fetch before current-state rendering.

## Consequences

Positive:

- Preserves the existing production URL, branding and static hosting.
- Meets Apple's Home Screen Web Push model without native iOS development or Apple Developer membership.
- Reuses existing Worker/D1 code and operational guardrails.
- Keeps scientific qualification separate from transport and allows independent source degradation.
- Avoids a new push-vendor dependency and recurring cost.

Costs and risks:

- A backend is required even though the frontend is static.
- Free-tier limits and scheduler behavior need active monitoring.
- iPhone installation and locked-device acceptance require owner-assisted physical testing.
- Browser/OS permissions, Focus and notification settings can prevent delivery outside SacoCast control.
- Multiple devices and expired subscriptions create lifecycle complexity.

## Rejected alternatives

- Offline-first architecture: conflicts with owner requirements and risks stale coastal information being mistaken for current.
- GitHub Actions as the only notification scheduler: schedule delay and inactivity behavior are unsuitable for the sole event path.
- Firebase as the initial transport: no-cost messaging is attractive, but it adds a vendor abstraction without solving the need for qualified event evaluation and preference storage.
- Supabase as the initial backend: technically viable but duplicates the existing Worker/D1 boundary and adds a second hosted operational system.
- Cloudflare KV as primary state: unsuitable for relational, idempotent event/device lifecycle compared with D1.

## Conditions of approval

This ADR is not production authorization. NOTIFY-002, NOTIFY-003 and NOTIFY-004 must pass their gates; NOTIFY-005 must obtain explicit deployment authorization and record physical-device evidence. No live subscriber, schedule, Worker/D1, VAPID or production route may be changed under this coordination checkpoint.

