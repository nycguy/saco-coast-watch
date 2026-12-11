# Historical Coastal Storm Library Checkpoint — 2026-12-11

## Package

WP3 Historical Storm Library is complete on the cumulative development branch.

## Implementation

- `docs/campaign-12h/historical-library-seed.json` records four recovered
  dossiers: April 2007, October 2012, March 2018 and December 2022.
- `scripts/build_historical_library.py` validates fixed windows, roles, HTTPS
  sources, claims, limitations, source hashes/hash-status, duplicate IDs and
  same-station Portland MLLW metrics. It provides local query filtering and
  comparison output that remains unavailable when no comparable observation
  exists.
- `scripts/capture_history.py` embeds the validated library into the existing
  durable history asset; `compact_history` preserves it without changing
  independent publication activation.
- The dashboard adds a progressively disclosed Historical Coastal Storm
  Library with local search and explicit evidence/completeness text.

## Validation

- Full local deterministic validation passed: 217 Python, 255 Node/Worker/alert,
  syntax, assembled artifact and all existing Chromium desktop/mobile suites.
- Historical library focused tests and capture-history regression tests passed.
- Coastal-intelligence fixture smoke passed at 390px and 1440px, including
  historical search and result rendering.

## Release and next action

The package remains development-only while the 72-hour operational acceptance
cohort is active. After this checkpoint is pushed, begin WP4 with deterministic
forecast-run archive contract fixtures for issuance, identity, horizons,
duplicates, retrospective captures and byte caps. No accuracy score is allowed.
