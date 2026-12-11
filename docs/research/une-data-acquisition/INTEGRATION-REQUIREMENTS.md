# Integration requirements

## Ingestion contract

Store source ID, provider, source URL, retrieval time, request interval, raw file name, raw SHA-256, HTTP status, response content type, and parser version. Keep raw, normalized, corrected, and published products separate.

Parse UNE timestamps with their supplied offset, retain the original string, and add a UTC-normalized field. Do not assume the local offset is constant across daylight-saving transitions.

Treat each measurement field and its corresponding `_qc` field independently. Map 1, 2, 3, 4, and 9 to good, not checked, suspect, bad, and missing, respectively, but preserve the original integer.

Do not infer units from field names. Use station documentation and a versioned data dictionary. Never convert Camp Ellis gage height to MLLW without an authoritative transformation.

## Scheduling

Use a daily incremental Box scan for new dated files, a less frequent metadata scan, and a bounded backfill job for missing days. Prefer monthly radar files when they provide equivalent coverage. Do not download daily and monthly files as separate observations.

## Failure isolation

A failed UNE station should produce an explicit stale or unavailable state for that station and not block other sources. Keep request counts and failures in a manifest. Apply exponential retry only to transient failures and stop on explicit access-denied responses.

## Product boundaries

Expose observed, predicted, modeled, corrected, and historical-analog values with distinct labels. Portland thresholds must remain station-scoped. Water quality must not be exposed as swimming safety. Offshore wave values must not be presented as beach-breaking height without a validated transformation.
