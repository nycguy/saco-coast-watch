# SCI-002 notification research amendment

Date: 2026-12-12 UTC  
Production effect: none

## Verification of the existing NOTIFY-001 decision

The current official Apple and WebKit documentation supports the existing NOTIFY-001 architecture rather than requiring a replacement:

- Apple documents Web Push for Home Screen web apps on iOS/iPadOS 16.4 and later, using the Push API, Notifications API, Badging API and service workers.
- Apple requires the permission request to follow a direct user gesture. The service worker must show a visible notification after an accepted push; silent delivery is not a safe Safari assumption.
- Apple documents VAPID, encrypted payloads, RFC 8030 delivery, provider response handling and the `*.push.apple.com` destination. Apple states that Apple Developer Program membership is not required for Web Push.
- WebKit documents standalone Home Screen launch, Lock Screen and Notification Center behavior, Focus integration and optional app badging. `manifest.id` is important for Home Screen app identity and Focus behavior.
- Cloudflare's current Workers limits page documents the Workers Free request, CPU and memory limits and warns that CPU time is only 10 ms per invocation on the Free plan. D1's current FAQ confirms that Free-plan overages stop D1 queries or writes rather than silently becoming free unlimited capacity.
- GitHub documents that scheduled workflows run on the default branch and can be delayed during high load. Public-repository schedules can be disabled after 60 days without repository activity. This supports the existing decision not to use GitHub Actions as the sole time-sensitive notification scheduler.

Authoritative references:

- https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers
- https://webkit.org/blog/13878/
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/d1/reference/faq/
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows

## Decision impact

No architecture replacement is indicated. The existing recommendation remains:

1. GitHub Pages hosts the online-first PWA and branded manifest/icon set.
2. A minimal versioned service worker receives Web Push, displays a visible notification, handles click/deep-link routing and performs only narrowly scoped shell caching.
3. The existing separately protected Cloudflare Worker/D1 boundary owns subscription registration, preferences, source evaluation, event lifecycle, deduplication, delivery retries and expired-subscription cleanup.
4. GitHub Actions remains appropriate for tests and validated public data publication, with a bounded backup dispatch role rather than sole notification scheduling.
5. Scientific event qualification remains upstream of notification transport. Transport success does not make a source, model or threshold scientifically valid.

## Additional implementation requirements

- The install education flow must precede permission education. Do not request notification permission on initial page load.
- A push payload must be small, versioned and safe if the source becomes stale between dispatch and click. The click route must request fresh public data before rendering a current conclusion.
- Use provider response classes explicitly: expired or invalid subscriptions are disabled or removed; transient provider failures use bounded retry; malformed or unauthorized requests fail closed.
- Use a stable event fingerprint and a location-scoped dedupe key. Do not deduplicate separate locations merely because their displayed text is equal.
- Quiet hours are a preference, not a scientific suppression of source state. Critical-hazard override behavior must be explicit and user-configurable.
- Badging is optional and cannot substitute for a visible notification or an in-app current-state indicator.
- Free-tier headroom must be measured against the actual owner account before provisioning or activation. Do not assume published limits prove current account capacity.

## Scientific class gates

The following are implementation-ready contracts, not enabled production categories:

| Event class | Current disposition |
|---|---|
| Official coastal alert | May proceed after LIVE-001 freshness and source-role contract |
| Portland observed threshold | Candidate, scoped only to NOAA station 8418150 and 12/13/14 ft MLLW |
| Portland forecast threshold | Blocked from skill claims until FCST-001/002 yields eligible pairs |
| Camp Ellis threshold | Disabled pending direct datum continuity |
| Qualified wave hazard | Disabled pending WAVE-001 local geometry and independent validation |
| Flood-model hazard | Disabled pending calibrated and independently validated model |
| Infrastructure hazard | Disabled pending protective geometry and qualified impact evidence |

The owner-authorized requirement is therefore technically feasible, but the current scientific evidence supports only narrowly scoped notification classes. NOTIFY-002 and NOTIFY-003 can proceed in isolated nonproduction environments using deterministic synthetic fixtures clearly marked nonoperational.
