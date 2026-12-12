# NOTIFY-001 event and subscription data model

This is a logical contract for NOTIFY-003. It does not authorize migration of production D1 or exposure of any private records.

## Public location profile

```json
{
  "location_id": "portland-8418150",
  "label": "Portland Gauge",
  "geometry_scope": "station",
  "timezone": "America/New_York",
  "sources": ["noaa-coops-8418150", "nws-coastal-flood"],
  "thresholds": [
    {"id": "minor", "value": 12.0, "unit": "ft MLLW", "source_scope": "NOAA CO-OPS 8418150"},
    {"id": "moderate", "value": 13.0, "unit": "ft MLLW", "source_scope": "NOAA CO-OPS 8418150"},
    {"id": "major", "value": 14.0, "unit": "ft MLLW", "source_scope": "NOAA CO-OPS 8418150"}
  ],
  "qualification": "operational_candidate"
}
```

Every non-Portland location must carry its own threshold, datum, source scope and qualification. Absence of a threshold is a configuration error, not permission to reuse Portland values.

## Push device record

Private backend fields:

- `device_id`: random opaque identifier.
- `endpoint`: Web Push capability URL, encrypted or otherwise access-controlled at rest; never public.
- `p256dh` and `auth`: subscription encryption material, private backend fields.
- `credential_hash`: hash of the device bearer credential; never return the raw credential after enrollment.
- `user_agent_family`: coarse optional diagnostic only; do not retain unnecessary fingerprinting data.
- `enabled`, `created_at`, `updated_at`, `last_success_at`, `last_failure_at`.
- `subscription_expires_at` when supplied by the browser/provider or inferred from delivery response.
- `deleted_at` only if a tombstone is needed for idempotent cleanup; otherwise delete the row on explicit user deletion.

No email address or private home address is required for push enrollment. Public location IDs and preferences are stored separately from endpoint capability material where practical.

## Preference record

```json
{
  "locations": ["portland-8418150"],
  "categories": ["official_alert", "water_observed", "water_forecast"],
  "minimum_severity": "moderate",
  "lead_times_minutes": [60, 1440],
  "quiet_hours": {"enabled": true, "start": "22:00", "end": "07:00", "timezone": "America/New_York"},
  "critical_hazards_override_quiet_hours": false,
  "channels": {"push": true},
  "schema_version": 1
}
```

Validation must reject unknown locations, unsupported categories, impossible times, invalid timezone identifiers, thresholds without scientific qualification and preference objects that exceed size limits. Defaults must be conservative and actionable; no broad all-location/all-category default is implied.

## Normalized event record

```json
{
  "event_id": "uuid-or-stable-source-id",
  "event_key": "portland-8418150:water_forecast:2026-12-13T18:00Z",
  "location_id": "portland-8418150",
  "category": "water_forecast",
  "source_role": "official_forecast",
  "source_id": "noaa-coops-total-water-guidance",
  "source_url": "https://...",
  "issued_at": "2026-12-12T13:00:00Z",
  "valid_from": "2026-12-13T17:00:00Z",
  "valid_to": "2026-12-13T19:00:00Z",
  "severity": "moderate",
  "value": 13.2,
  "unit": "ft MLLW",
  "datum": "MLLW",
  "quality": {"state": "qualified", "stale": false, "uncertainty": null},
  "lifecycle": "active",
  "fingerprint": "sha256-of-material-fields",
  "deep_link": "/?view=outlook&location=portland-8418150&event=...",
  "expires_at": "2026-12-13T19:30:00Z"
}
```

The `source_role` values are controlled vocabulary: `official_alert`, `observation`, `astronomical_prediction`, `official_forecast`, `sacocast_forecast`, `qualified_model_prediction`, `qualified_impact_prediction`, `research_only` and `unavailable`. The service must not collapse these roles into one generic “warning” source.

## Lifecycle and delivery records

The backend needs indexed records equivalent to:

- `notification_events`: event key, fingerprint, lifecycle, source/quality metadata, first/last observed, valid window, current severity and last material change.
- `notification_deliveries`: device ID, event ID, transition kind (`start`, `escalation`, `change`, `deescalation`, `expiry`, `cancellation`), dedupe key, status, attempt count, next attempt, provider response class and timestamps.
- `notification_test_requests`: device ID, request time, one-use token/status and expiry; test sends must be rate limited and never use a live hazard payload.
- `operational_health`: source fetch status, evaluator status, queue depth, last successful cycle and bounded error code. No subscription endpoint or VAPID material belongs here.

The dedupe key must be unique for device, event, transition and material fingerprint within the configured retention window. A retry of the same key must never create a second user-visible notification.

