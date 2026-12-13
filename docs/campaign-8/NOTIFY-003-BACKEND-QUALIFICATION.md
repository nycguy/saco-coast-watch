# NOTIFY-003 backend preference qualification

This checkpoint closes the previously identified backend preference gap on the
assigned branch `implementation/coastal-platform-notification-backend` and is
integrated into `implementation/coastal-platform-campaign-8` at code
checkpoint `c14a3483e4261afd227bbf5cb5b456bb0736ddbe`. It remains
nonproduction. No live
credentials, Worker/D1 connection, subscriber, VAPID, schedule, or push state
was changed.

## Implementation

The implementation is split across two tested commits:

| Commit | Scope |
| --- | --- |
| `97ca26f` | Canonical preference normalization, additive migration `0007_notification_preferences.sql`, API persistence/readback, event/threshold delivery suppression, critical-hazard payload propagation, and regression tests. |
| `0919cdc` | Pre-migration schema fallback and explicit critical-hazard input handling. |
| `25644e2` | Regression coverage for official extreme/immediate critical-hazard propagation. |
| `9a2861f` | Accept the UX branch's `criticalHazardsOverrideQuietHours` alias while storing the canonical backend field. |
| `d1b9181` | Publish the final backend qualification record and branch checkpoint. |

The canonical event preference shape preserves the legacy `starts`, `ends`,
`changes`, and `sound` selectors and adds:

```json
{
  "quietHours": {
    "enabled": false,
    "start": "22:00",
    "end": "07:00",
    "timezone": "America/New_York"
  },
  "criticalHazardOverride": true
}
```

Missing fields receive safe defaults. Invalid civil times, non-IANA or
unsupported time zones, non-boolean override values, malformed JSON and
unowned device credentials fail closed. The only currently qualified civil
time zone is `America/New_York`; wall-clock evaluation uses `Intl` at the
actual event instant, so spring-forward and fall-back transitions do not use a
fixed-offset approximation. Equal start/end values intentionally represent a
full-day quiet period.

For branch integration, the backend accepts both the canonical
`criticalHazardOverride` field and the UX branch's
`criticalHazardsOverrideQuietHours` alias, but always returns the canonical
field.

Quiet hours are enforced twice for lifecycle events: before an outbox row is
created and again before delivery, so a preference change or a queued event
cannot bypass the policy. Suppressed rows remain pending and are rescheduled;
they are not silently marked delivered or permanently discarded. Threshold
delivery applies the same policy and leaves crossing state retryable while
suppressed. Explicitly marked critical NWS hazards (`critical=true`,
`severity=Extreme`, or `urgency=Immediate`) bypass quiet hours only when
`criticalHazardOverride` remains enabled. Threshold readings bypass only when
their qualified source explicitly carries `criticalHazard=true`; no critical
status is inferred from research, stale, malformed, or unsupported readings.

## Storage and migration boundary

Migration `alerts/migrations/0007_notification_preferences.sql` adds typed
quiet-hours and override columns to `push_devices` and an index. It does not
rewrite subscribers, alert state, subscriptions, or delivery history. The
existing JSON envelope remains the compatibility record. If a Worker is staged
before the migration, the store detects the missing-column error and falls
back to JSON-only persistence with the same normalized/readback contract.

The migration is not applied by this session. The current release workflow's
explicit D1 migration list ends at `0006`; an owner-controlled release review
must add and preflight `0007` in the established migration order before any
production Worker/D1 use. No workflow or production state was modified here.
The existing rollback boundary remains whole-candidate rollback/expiry. A
live D1 schema rollback is not automatic or destructive; if `0007` is ever
applied, its owner-controlled reversal must preserve the JSON envelope and
existing subscriber/device records.

## Evidence

```text
cd alerts && npm test
134 tests, 134 pass, 0 fail
```

The repository-wide Node regression command also passed:

```text
node --test tests/*.test.mjs alerts/test/*.test.mjs
163 tests, 163 pass, 0 fail
```

The suite includes:

- API persistence/readback with ownership-bound bearer credentials;
- legacy selector normalization and pre-0007 JSON fallback;
- invalid timezone/time and malformed preference rejection;
- America/New_York spring-forward and fall-back boundaries;
- overnight and full-day quiet periods;
- event enqueue and queued-delivery suppression;
- threshold suppression with no provider call and critical override behavior;
- critical NWS severity/urgency propagation;
- retry/expiry/dedupe preservation and existing fail-closed source metadata;
- additive migration constraints and non-destructive rollback boundary checks;
- existing origin, credential, endpoint, payload, ownership and deep-link
  security tests.

No physical-device, HTTPS owner review, real notification provider, live D1
migration, production release, or NOTIFY-004 acceptance is claimed. The next
integration action is an owner-reviewed migration/workflow update followed by
consumer integration with the notification UX branch; production remains
unchanged.
