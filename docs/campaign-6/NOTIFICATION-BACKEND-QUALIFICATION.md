# ENG-007 NOTIFY-003 backend qualification

Date: 2026-12-12 UTC

This is an isolated, nonproduction qualification checkpoint. It does not
enroll subscribers, mutate Worker/D1, expose secrets, send a notification, or
change a production schedule.

## Verified boundary

The existing `alerts/` Worker/D1 implementation was inspected and retained.
Its existing tests cover authenticated subscription enrollment and deletion,
CSRF/origin checks, rate limits, VAPID/web-push encryption, preference
enforcement, deduplication, event lifecycle, retries, expired-subscription
cleanup, threshold state and cron health. ENG-007 adds two bounded contracts:

- `alerts/src/notification-contract.mjs` fails closed unless a candidate has a
  qualified location, eligible source role, explicit source/time, current
  freshness and an eligible scientific maturity.
- `alerts/src/push-threshold-checks.mjs` renders threshold notification times
  through the shared `time-format.mjs` contract as America/New_York with an
  explicit EST/EDT label. Raw source timestamps remain unchanged for state and
  audit calculations.

Research-only, stale, malformed, future, and non-qualified-location fixtures
are rejected. Camp Ellis, wave/runup, flood-model and infrastructure-impact
classes remain disabled by the SCI-002 contract; no new notification category
was introduced.

## Evidence

```text
node --test tests/*.mjs alerts/test/*.test.mjs
node --check alerts/src/notification-contract.mjs alerts/src/push-threshold-checks.mjs
```

The full local suite and the new metadata/DST contract tests must pass on the
published ENG-007 checkpoint. This evidence is backend contract qualification,
not owner approval for release or live delivery.

