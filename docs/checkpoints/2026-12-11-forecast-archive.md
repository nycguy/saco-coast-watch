# Forecast Archive Health Checkpoint — 2026-12-11

## Package

WP4 — Forecast archival and verification infrastructure, development-only
archive health.

## User need

Future coastal briefings need a durable record of which forecast runs were
actually issued and captured, without silently treating a late or retrospective
capture as an operational forecast cohort. The first safe capability is an
audit of capture completeness, not an accuracy score.

## Selected design

`scripts/build_forecast_archive.py` validates the recovered forecast-run
contract from the next-generation research. Each run retains nominal cycle,
actual issuance, first capture, optional publication, capture kind, source URL,
raw SHA-256, variable, units, vertical datum, geographic identity and every
valid time/value point. The validator produces bounded metadata: valid run
count, operationally eligible count, duplicate count, late-capture count,
retention status and byte-budget status.

Operational eligibility requires a genuine issue time, valid identity and
datum fields, unique finite points, at least one point at or after issuance,
and a first capture no later than the first valid point. Retrospective archive
runs are retained as evidence but are never eligible for an operational
cohort. Future timestamps, malformed archives and missing points fail closed.

## Alternatives rejected

- Forecast accuracy or skill scoring was rejected because no validated,
  station-equivalent observation pairing and issue-time cohort exists yet.
- Reconstructing historical runs from model grids was rejected for operational
  eligibility; reconstruction remains research evidence only.
- Adding a new production collector was rejected during the active reliability
  cohort; the contract is independently reviewable before any collector or
  publication change.

## Source and scientific limits

The implementation validates provenance fields but does not fetch or assert
that a source URL is currently reachable. It does not convert datums, infer
beach conditions, compare model output to observations, or derive impact
ratings. A valid archive record means only that the supplied capture passed
the structural and timing gates.

## Acceptance evidence

- `tests/test_build_forecast_archive.py`: deterministic tests covering
  issuance, station/datum identity, horizons, duplicate points/runs,
  retrospective and late captures, future timestamps, retention, malformed
  input and byte caps.
- Focused package and regression set: 70 tests passed.
- No production scheduler, Worker, D1, Cloudflare, notification or delivery
  files were changed.

## Next gate

Investigate authoritative nearshore/offshore wave sources and Hampton Beach
geographic attribution for WP5. Keep forecast archive collection and scoring
out of production until issue-time and station/datum equivalence are proven.
