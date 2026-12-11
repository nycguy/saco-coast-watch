# Notification, Camera and Preference Checkpoint — 2026-12-11

## Package

WP7 — additive preference improvement and notification/camera contract review.

## Recovered implementation

The existing notification surface already supports device-owned event
preferences (starts, ends, meaningful changes and sound), custom thresholds,
bounded device history, origin/credential checks, deduplication, retry and
expiry handling. Existing Worker and service-worker tests cover those
contracts. The existing camera hub separates Ferry Beach live/archive media
from the Abellona live embed and keeps operator links and rights limitations.

## Implemented change

Camera selection now persists under the existing local preference key in
`localStorage`, with a session-storage fallback for compatibility. The default
remains Ferry Beach, and switching away still pauses/deactivates the Ferry
stream. This is a device-local display preference and does not create a
subscriber record, change notification delivery or retain copied imagery.

## Deferred safely

Location/category-specific notifications and IANA quiet hours were not added to
the Worker or subscriber schema. They need a separately reviewed additive
contract, DST policy, migration replay, global budget and rollback plan. No
production schedule, delivery accounting, VAPID identity, sound behavior or
notification history was changed in this package.

## Acceptance evidence

- `tests/tide_outlook_smoke.py` verifies camera selection is stored locally,
  survives reload and can return to Ferry Beach.
- Existing Node/Worker notification suites remain unchanged and pass in the
  full validation run.
- No production data, subscriber, Worker, D1, Cloudflare or schedule files
  were changed.

## Next executable task

Begin WP8 integrated mobile UI/UX review across the accumulated outlook, river,
history, wave and map disclosures. Preserve Current Conditions as the first
substantive content, reduced-motion system behavior, hazard semantics and all
existing deep links.
