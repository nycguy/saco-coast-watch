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

Final local validation passed with pinned dependencies on 2026-12-11 UTC:

- Python: 194 passed.
- Node/Worker: 250 passed.
- Syntax, assembled artifact, publication integrity, refresh/recovery and workflow-contract checks passed.
- Pinned Chromium browser smoke passed for map, tide/OFS + Coastal Briefing, responsive/accessibility, weather alerts, Camp Ellis, EastCast and mocked push UI.
- Responsive/accessibility coverage passed at 320, 375, 390, 430, 768 and 1440 px, including keyboard/disclosure/focus, reduced motion, 200% text, stale/missing/partial states and chart source-time labeling.

No test notification was sent. The only provider failure observed was the intentional mocked 503 case, which the suite isolated and still reported as passing behavior.

## Release and rollback

Release only after owner authorization and completed 72-hour operational acceptance. Rollback is a shell-only Pages application rollback to the prior approved application revision; the data-delivery publication and operational cohort must remain untouched.

Production `main` remains unchanged at `bd2402c5986ec912743436f06ba32ed026f49992`. Physical iPhone Safari/PWA safe-area, audio, install and background behavior remain acceptance tests; this candidate is not deployed.
