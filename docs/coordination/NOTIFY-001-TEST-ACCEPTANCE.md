# NOTIFY-001 testing and production acceptance framework

NOTIFY-001 is complete as architecture research only. The following gates belong to later implementation and qualification assignments.

## Deterministic unit tests

- Manifest JSON validity, required `id`, `name`, `start_url`, `scope`, standalone display, theme/background colors and ordinary/maskable icon dimensions.
- Service-worker syntax, registration scope, push payload validation, immediate visible notification behavior, badge feature detection and notification-click routing.
- Permission workflow state machine: not requested, granted, denied, blocked, unsupported and re-prompt guidance.
- Subscription registration, credential ownership, preference validation, delete/unsubscribe and expired-subscription removal.
- Location and category filtering, minimum severity and lead-time matching.
- Portland boundary values exactly at 12.0, 13.0 and 14.0 ft MLLW, with below/above cases; tests proving those values do not apply to other locations without a qualified record.
- Source-role and datum validation, missing/stale/malformed/conflicting input handling and unavailable-source degradation.
- Event fingerprinting, deduplication, cooldown, start/escalation/change/de-escalation/expiry/cancellation transitions and retry backoff.
- Quiet hours across daylight-saving transitions and critical-hazard override policy.
- Payload size, deep-link safety, URL allow-listing and redaction of private fields.

## Integration and security tests

- Browser-to-Worker enrollment over HTTPS with CSRF/origin checks, rate limits and no raw credential reuse.
- Private subscription data is not returned by public endpoints, logs, artifacts, frontend bundles or error messages.
- VAPID private key never appears in repository contents, build output, browser JavaScript or test snapshots.
- A stolen/invalid device credential cannot read or modify another device's preferences.
- Worker/D1 migration is additive and rollback/recovery is documented without deleting existing subscribers.
- Queue processing is idempotent under concurrent cycles and does not send duplicate delivery attempts for one dedupe key.
- Provider `404`/`410` disables/removes an expired subscription; transient `429`/`500`/`503` retries with bounded backoff; permanent malformed/auth errors fail closed.
- One failed source does not suppress unrelated qualified event classes.

## Browser and artifact tests

- Playwright desktop, tablet and iPhone-sized contexts at 320, 375, 390, 430, 768 and 1440 CSS pixels.
- No horizontal overflow, accessible focus order, keyboard operation, screen-reader labels, text zoom, reduced-motion and forced-color checks.
- Home Screen installation instructions and standalone layout smoke. Emulation is recorded as emulation only.
- Notification permission is never requested on initial load.
- Mocked push receipt while the page is closed, notification click deep-link and fresh-data reload.
- Production assembly verifies the manifest, service worker, HTML, JS, CSS, icons and every referenced asset actually exist in the deployable artifact.
- Post-deployment live checks verify the browser-facing manifest/service worker/icon URLs and stable deep links.

## Physical iPhone acceptance

Owner-assisted testing on a physical iPhone remains mandatory before production acceptance:

1. Open the HTTPS production candidate in Safari.
2. Add SacoCast to the Home Screen.
3. Launch from the icon and verify standalone mode with no Safari toolbar/navigation controls.
4. Use the deliberate Monitor control to enable notifications.
5. Send a controlled test notification and verify it arrives while SacoCast is closed.
6. Lock the iPhone and verify delivery appears on the Lock Screen/Notification Center.
7. Tap the notification and verify the relevant SacoCast content opens, then refreshes current data.
8. Change location/category/severity/lead-time/quiet-hour preferences.
9. Disable notifications and delete the subscription; verify subsequent test delivery stops.
10. After a later application deployment, re-open the installed app, verify service-worker update behavior and receive a new controlled test notification.

Record device model, iOS version, installation date, app revision, test timestamps, notification result and any OS permission/Focus settings. Do not publish endpoint, credential or personal-device identifiers.

## Non-claims

Passing automated or emulated tests does not prove physical iPhone delivery, Apple Watch mirroring, emergency-alert reliability, scientific model validity, accessibility certification or production readiness.

