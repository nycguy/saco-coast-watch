# Forecast verification foundation

Phase II does not claim a forecast-accuracy result. The acquired archives are
observations and predictions, while a valid forecast-verification record must
preserve what was issued, when it was issued and what valid time it described.

## Eligibility contract

An eligible pair must have:

- an identified forecast source and station or grid location;
- an issued forecast with `issue_time_utc`;
- a valid forecast time with `valid_time_utc`;
- a documented lead time;
- a compatible observation definition, unit and datum;
- an observation retrieval time and quality state;
- an explicit spatial matching rule;
- no use of data published after the forecast issue time.

Retrospective model output, reanalysis and hindcast are not issued forecasts.
They may be analyzed separately, but they must not be placed in the same
forecast skill sample without a distinct role label.

## Required matching fields

`source_id`, `forecast_source`, `station_id` or grid identifier,
`issue_time_utc`, `valid_time_utc`, `lead_time_seconds`, `variable`, `unit`,
`datum`, `forecast_value`, `observation_time_utc`, `observed_value`,
`observation_quality_state`, `spatial_rule`, and `provenance_ref`.

## Statistics policy

Only calculate accuracy statistics after eligibility filtering and an explicit
minimum sample review. Preserve `insufficient_sample` when the sample is too
small, the event coverage is incomplete, or the forecast and observation
definitions are not comparable. Reserve independent events for out-of-sample
evaluation; do not split six-minute records from one storm across calibration
and validation as if they were independent events.

The current Phase II archive has not assembled a sufficient issued-forecast
archive. No forecast MAE, bias, correlation, hit rate or false-alarm rate is
reported.

