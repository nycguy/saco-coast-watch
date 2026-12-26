# Local Impact Evidence model

Scope: owner-curated, chat-intake local coastal observations for INTEL-PRODUCT-REVIEW-01  
Status: planning/data contract only  
UI status: hidden until real structured evidence exists  
Raw-data status: private; only reviewed derived products may become public

## Purpose

Store a precise observation of what happened at a named location, join it to SacoCast data captured for the same time, and support a later conditional analogue statement:

- what is likely happening now; or
- when the same type of impact may begin under a forecast scenario.

The first release is a single-variable onset rule based on Camp Ellis and Portland water-level/tide information. Wind, waves and other modifiers are future extensions, not current requirements.

## Record shape

Each record should contain the following fields.

### Identity and provenance

- record_id: stable private identifier;
- schema_version;
- created_at_utc;
- created_by: owner-curated;
- source_role: first_hand_owner_observation or owner-curated-local-report;
- raw_report_ref: private reference only;
- media_refs: private references only;
- public_release_status: private, review_pending, derived_only or released_compact.

### Location

- location_id;
- location_name;
- latitude;
- longitude;
- coordinate_reference: WGS84;
- spatial_radius_ft;
- spatial_radius_status: provisional, revised or qualified;
- location_notes: private or permission-cleared context.

Initial location:

- location_name: Eastern Ave corner;
- latitude: 43.465036;
- longitude: -70.381060;
- spatial_radius_ft: 15;
- spatial_radius_status: provisional.

The radius is an initial impact extent, not a surveyed flood boundary.

### Phenomenon

The report must select one or more known observed phenomena:

- splashover;
- overwash;
- roadway_flooding;
- standing_water;
- erosion_or_debris.

Definitions for intake:

- splashover: intermittent wave uprush, spray or water crossing a barrier or edge;
- overwash: water and/or sediment moving landward over a beach, dune or berm;
- roadway flooding: water observed on the roadway, whether the mechanism is known or not;
- standing water: pooled or persistent water observed at the location;
- erosion_or_debris: observed erosion, sediment movement, debris deposition or related physical change.

If the report does not identify the phenomenon, pause intake and ask the owner for clarification. Do not publish an unclassified event.

### Timing

Store all available times in both machine and human forms:

- onset_time_utc;
- onset_time_et;
- peak_time_utc;
- peak_time_et;
- recovery_time_utc;
- recovery_time_et;
- time_precision: exact, approximate_to_minute, approximate_to_15_minutes, approximate_to_hour or date_only;
- timing_basis: direct_observation, photo_timestamp, video_timestamp, witness_statement or inferred_from_sequence.

The first priority is onset_time. Peak and recovery improve the event record but must not be invented.

### Observation

- observation_text_private;
- onset_description;
- peak_description;
- recovery_description;
- evidence_media_available;
- directness: directly_observed, reported_by_contact or derived_from_media;
- confidence_note: narrative limitation only, not a numeric probability;
- follow_up_questions;
- reviewer_notes.

### Environmental context bindings

For each source, preserve native values and explicit availability:

- camp_ellis:
  - value;
  - units;
  - datum/reference;
  - observation_or_forecast;
  - issue_time;
  - valid_time;
  - retrieval_time;
  - capture_status;
- portland_8418150:
  - value;
  - units;
  - datum/reference;
  - observation_or_tide_prediction_or_model_guidance;
  - issue_time;
  - valid_time;
  - retrieval_time;
  - capture_status;
- ndbc_44007:
  - wind_speed;
  - gust;
  - wave_height;
  - wave_period;
  - wave_direction;
  - observation_time;
  - capture_status;
- nws:
  - alert_identity;
  - alert_status;
  - forecast_values;
  - issue_time;
  - valid_time;
  - capture_status;
- cameras:
  - camera_identity;
  - frame_time;
  - frame_ref;
  - capture_status.

Missing or uncaptured data must be represented explicitly. Do not fill a missing value with zero.

### Evidence maturity

Evidence maturity is separate from phenomenon classification:

- reported: an owner-curated observation has been recorded;
- corroborated: another independent source or repeated observation supports the event;
- analogue_eligible: the record is suitable for a clearly labelled historical analogue comparison;
- validated_relationship: repeated evidence and independent review support a reusable relationship.

A single record may be analogue_eligible for a preliminary documented precedent without being a validated relationship.

### Derived rule

Initial rule type:

- location_specific_water_level_onset;
- trigger_sources: Camp Ellis and Portland;
- trigger_mode: source-native values retained together;
- modifiers: none initially;
- threshold_value: populated only from actual observation;
- threshold_units_and_datum: preserved for each source;
- threshold_is_approximate: true;
- rule_status: preliminary_documented_precedent;
- applicability: named location and provisional radius only;
- evidence_record_ids;
- last_reviewed_at_utc.

Do not convert Camp Ellis and Portland values into one common threshold unless a separate datum/science qualification authorizes that operation.

### Derived product

A public compact product may contain:

- named location;
- phenomenon;
- likely onset window or current assessment;
- matched current/forecast conditions;
- number of supporting observations;
- evidence maturity;
- source roles and times;
- limitations;
- public release status.

It must not contain:

- raw private narrative;
- contact identity;
- private media;
- unsupported property or road safety conclusion;
- universal threshold;
- hidden source disagreement.

## Example future derived statement

“Splashover may begin near the forecast 13.5 ft window at Eastern Ave corner, approximately 2:00–3:00 PM ET. This is based on one documented onset precedent at this location using Camp Ellis and Portland water-level context. The relationship is preliminary and does not establish conditions elsewhere.”

This example is a template only. It is not a current forecast or observed condition.
