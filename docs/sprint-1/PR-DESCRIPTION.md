# Implement Sprint 1 discovery and clarity

## Summary

This candidate improves first-visit comprehension on small screens while preserving SacoCast’s existing static architecture and scientific guardrails.

## Changes

- Added a compact Current Conditions overview after the introductory orientation.
- Promoted NOAA NDBC buoy 44007 sea-state measurements into the primary Sea Conditions view.
- Kept advanced pressure measurements in an accessible disclosure.
- Moved the existing weather/observation panel earlier in the runtime dashboard order.
- Clarified fixed-window Coastal Briefing presentation and modal terminology.
- Changed manual Refresh to a bounded in-place refresh through the existing publication client, with explicit full-reload recovery.
- Added deterministic tests and updated the existing mobile briefing contract for the approved copy change.

## Safety

No new source, dependency, scheduler, notification category, subscriber migration, Worker configuration or production deployment is included.

## Validation

See `docs/sprint-1/SPRINT-1-CHECKPOINT.md` for the test matrix, screenshots, blockers and acceptance status.

## Release and rollback

Release only after owner authorization and completed 72-hour operational acceptance. Rollback is a shell-only Pages application rollback to the prior approved application revision; the data-delivery publication and operational cohort must remain untouched.
