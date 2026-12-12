# NOTIFY-001 research report

**Inspected:** 2026-12-12  
**Scope:** Authoritative platform behavior and current repository architecture  
**Production state:** Unchanged

## Platform evidence

### Apple and WebKit

Apple documents standards-based Web Push for Home Screen web apps on iOS/iPadOS 16.4 and later. The required combination is a manifest, standalone Home Screen web app, service worker, Push API, Notifications API and backend Web Push sender. Apple explicitly describes permission as a user-gesture flow and states that Apple Developer Program membership is not required. Apple also documents VAPID, encrypted payload preparation, RFC 8030 delivery, `TTL`, `Urgency`, optional `Topic`, the `*.push.apple.com` network destination and response handling for expired subscriptions.

WebKit documents that standalone Home Screen web apps have their own app-like launch context without browser toolbar controls. It also documents Lock Screen, Notification Center, Focus and paired Apple Watch integration, plus the Badging API for installed web apps. The app must still treat badges as a desirable enhancement rather than a hard requirement because browser/OS support and user settings vary.

The design consequence is important: a SacoCast iPhone notification flow must first teach the user how to install the app, then ask for permission from a visible control. A first-visit JavaScript prompt is both poor UX and incompatible with the documented iOS requirement.

### Web platform behavior

The Push API can wake a service worker when the app is not in the foreground. A `PushSubscription` contains a capability endpoint and encryption keys. The endpoint must be treated as secret because possession of it is sufficient to attempt delivery. Persistent notifications must be created from the service worker for mobile behavior and click handling.

The service worker must display an actual user-visible notification for accepted pushes. It may set or clear an application badge where supported, but badge support cannot replace notification delivery. Notification clicks must focus or open a SacoCast URL and then allow the page to retrieve a fresh public data publication.

### Repository inspection

The inspected production baseline already contains:

- `manifest.webmanifest`, Apple touch icon and ordinary/maskable SacoCast icons.
- `push-sw.js` and mocked browser push enrollment tests.
- An isolated alert Worker/D1 boundary with VAPID, device registration, preference validation, delivery queue, event transitions, threshold preferences and guarded release workflow.
- Existing UX-001/UX-002 monitor concepts and a physical-iPhone testing gap recorded as unresolved.
- Existing production restrictions that prohibit accidental Worker/D1 deployment, subscriber mutation, secret publication and live notification tests without owner-controlled device/session.

The new requirement changes the product priority and removes offline-first ambiguity. It does not authorize modifying these assets or deploying them.

## Scientific operational consequence

Transport reliability does not make a hazard scientifically valid. Each event evaluator must carry source role, source URL or publication identity, location profile, issue/retrieval/valid times, units, datum, quality state, uncertainty/coverage and qualification status. A missing or stale source must not create a false cancellation, false all-clear or notification based on an old value. Event classes must have independent failure boundaries.

Portland 12/13/14 ft MLLW thresholds remain station-specific. A notification for another location requires that location's own documented threshold and datum. Camp Ellis source-native gage height is not silently converted to Portland MLLW.

## Delivery policy

The system should notify on transitions and material changes, not every polling result. A stable event fingerprint should combine the event class, location, source role, severity, relevant valid window and material payload fields. A deduplication record must be written before a send attempt, with an idempotent retry path. Escalations, de-escalations, expiry and cancellation are distinct lifecycle transitions. Quiet hours may suppress noncritical notifications; the user-facing policy must disclose what “critical” means and how iOS Focus/notification settings still control delivery.

## Source links

- Apple, *Sending web push notifications in web apps and browsers*: https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers
- WebKit, *Web Push for Web Apps on iOS and iPadOS*: https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/
- WebKit, *WebKit Features in Safari 16.4*: https://webkit.org/blog/13966/webkit-features-in-safari-16-4/
- WebKit, *WebKit Features in Safari 18.4* (declarative push context): https://webkit.org/blog/16574/webkit-features-in-safari-18-4/
- MDN, *Push API*: https://developer.mozilla.org/en-US/docs/Web/API/Push_API
- MDN, *Notifications API*: https://developer.mozilla.org/en-US/docs/Web/API/Notifications_API
- MDN, *Display a badge on the app icon*: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/How_to/Display_badge_on_app_icon
- Existing repository architecture: `docs/ARCHITECTURE-DECISIONS.md`, `docs/engineering/ARCHITECTURE.md`, `alerts/` and `docs/ux/`

