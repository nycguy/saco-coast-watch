# SCI-002 Codex integration contract

This contract is for isolated engineering consumption. It is not production authorization and does not grant permission to publish restricted research data, modify Worker/D1 resources, activate schedules or enable unvalidated notifications.

## Product maturity contract

Every scientific product consumed by Codex must carry a maturity value from the registered vocabulary:

`raw_source_data`, `structurally_validated`, `scientifically_qualified_observation`, `descriptive_historical_evidence`, `synthetic_numerical_benchmark`, `hypothetical_research_scenario`, `actual_site_research_simulation`, `calibrated_model`, `independently_validated_model`, or `operationally_qualified_product`.

Codex must not promote a product to a higher value based on file presence, a successful parser, a passing synthetic test or a visually plausible map.

## Required common record envelope

Any normalized observation, forecast, historical evidence record, model result or notification candidate should use this envelope, with nulls where a field is genuinely unavailable:

```json
{
  "record_id": "stable-source-scoped-id",
  "assignment_id": "SCI-002-or-source-assignment",
  "source_role": "observation|astronomical_prediction|official_forecast|model_guidance|historical_evidence|inventory|research_scenario",
  "source_id": "source-and-station-or-record-id",
  "source_url": "https://authoritative-source.example/record",
  "location_id": "qualified-public-location-profile",
  "geometry": null,
  "geometry_crs": null,
  "observed_at": null,
  "issued_at": null,
  "valid_from": null,
  "valid_to": null,
  "time_precision": "exact|minute|hour|day|event-window|unknown",
  "value": null,
  "unit": null,
  "vertical_datum": null,
  "horizontal_crs": null,
  "quality": {
    "state": "raw|qualified|stale|missing|malformed|conflicting|restricted",
    "source_qc": null,
    "uncertainty": null
  },
  "maturity": "registered-vocabulary-value",
  "rights": "public|private-research|permission-pending|source-specific",
  "provenance": {
    "archive_manifest": null,
    "content_sha256": null,
    "processing_script": null,
    "processing_version": null
  }
}
```

## Engineering rules

1. Keep observation, astronomical prediction, official forecast, model guidance, SacoCast-derived assessment and research-only scenario as separate roles.
2. Require explicit source and location scope. Portland station 8418150 thresholds of 12.0, 13.0 and 14.0 ft MLLW must not be inherited by Camp Ellis or another location.
3. Treat stale, missing, malformed, conflicting or datum-incompatible inputs as unavailable for that event class. Do not emit a false cancellation or all-clear from missing input.
4. Preserve native Camp Ellis USGS gage height in feet above NAVD88 until a direct sensor-zero tie supports a documented transformation. Do not convert it to Portland MLLW in application code.
5. Treat NOAA ENC depths, soundings and contours as chart evidence. Do not present them as a continuous bathymetric surface.
6. Keep WAVE-001 synthetic runup and benchmark results separate from actual-site predictions. Do not create a splashover notification category from the benchmark.
7. Treat EXPOSURE-001 assets as inventory. Do not label an asset flooded, damaged, closed, unsafe or at risk from proximity, elevation or a model scenario alone.
8. Keep UNE records private unless a source-specific written permission record allows the exact display, redistribution, automated acquisition and derived-product use.
9. Historical forecast scoring must require original issue time, valid time, source identity and reproducible forecast version. Subsequent observations or revised model output cannot stand in for an as-issued forecast.
10. Notification payloads must identify source role, location, relevant time window, freshness and maturity. Experimental model categories remain disabled until their scientific gates pass.

## Handoff products

- `SCI-002-SOURCE-INVENTORY.json` is the source and rights inventory.
- `SCI-002-RELEASE-GATES.json` is the scientific gate matrix.
- `SCI-002-ASSIGNMENT-STATUS.json` is the branch and evidence reconciliation.
- DATA-003 permission-cleared historical derived products may be consumed under their existing contracts. Raw UNE files remain private.
- SCI-001 and GIS-004 bathymetry archives remain research evidence. Do not publish raw private archive bytes through the frontend.
- IMPACT-001/002 records may support evidence-led UI surfaces, but geometry and uncertainty must be displayed honestly.

## Notification event eligibility

| Class | Current status | Required source gate |
|---|---|---|
| Official NWS alert | Candidate only | LIVE-001 source and freshness contract |
| Portland observed water threshold | Candidate for existing station profile | Current qualified NOAA CO-OPS observation and Portland-only 12/13/14 ft MLLW contract |
| Portland forecast water threshold | Not skill-qualified | FCST-001/002 verification and current official forecast contract |
| Camp Ellis threshold | Disabled | SCI-001/GIS-004 direct datum continuity and location-specific thresholds |
| Wave or splashover | Disabled | WAVE-001 plus local geometry, datum and independent validation |
| Flood-model prediction | Disabled | Calibrated and independently validated model |
| Road or infrastructure impact | Disabled | EXPOSURE-001 geometry plus qualified event/model evidence |

## Required tests for engineering integration

- Missing, stale, malformed and conflicting source fixtures.
- Exact Portland threshold boundary cases at 12.0, 13.0 and 14.0 ft MLLW, plus below and above cases.
- Rejection of Portland thresholds for a non-Portland location without an explicit qualified profile.
- Native Camp Ellis NAVD88 representation with no implicit MLLW conversion.
- Source-role separation between observations, predictions and forecasts.
- Event fingerprint, duplicate, escalation, de-escalation, expiry and cancellation transitions.
- Safe deep links and redaction of private subscription, UNE and Drive identifiers.
- Artifact checks proving that manifests, service worker, icons, scripts and data referenced by the assembled candidate exist.

## Release boundary

The current contract supports research handoff and isolated implementation. It does not authorize merge to `main`, deployment, production Worker/D1 mutation, recurring schedules, subscriber changes, external correspondence, restricted-data publication or activation of any unvalidated notification category.
