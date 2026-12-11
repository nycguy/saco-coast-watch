# Risk register

| Risk | Impact | Mitigation | Status |
|---|---|---|---|
| Forecast archive silently becomes a schema-only claim | Misleading historical verification | Require real capture evidence, coverage report, and retrieval tests | open |
| Weak forecast-observation sample presented as accuracy | Scientific harm | Minimum sample/uncertainty gates; show collection progress | open |
| Portland values transferred to beaches | Unsafe local interpretation | Preserve station/datum and UI disclaimers | controlled |
| GIS layer mistaken for inundation | Unsafe map use | Separate roles, legends, CRS/date/provenance | controlled |
| Protected operational cohort disturbed | Production reliability loss | Development branch only; no schedules/deploys/subscriber access | controlled |
| Unbounded raw data or imagery growth | Cost/reliability risk | Byte caps, retention, link-only imagery, zero-cost review | open |
| Temporary evidence lost | Recovery/accounting failure | Commit compact evidence and register paths | in progress |
| Forecast interval treated as point observation | Biased lead-time verification | Preserve native intervals and implement interval-aware pairing before accuracy claims | open |
| Revision history collapsed in health summaries | Misleading archive coverage | Track exact captures separately from product revisions | open |
| Stale or oversized publication consumes client resources | Mobile failure / quota pressure | Add response-size ceilings, stale-bundle age rechecks and source-specific backoff | open |
| Rolling imagery expands Git history | Zero-cost sustainability failure | Prefer bounded external/durable history and repository growth gates | open |
| Surveyed vegetation geometry overread as current shoreline | Misleading geographic comparison | Preserve shore type, survey year, source role and historical-only language | controlled |
