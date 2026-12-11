# SacoCast Sprint 1 Checkpoint

## Scope

Implementation branch: `implementation/sacocast-s1-discovery-clarity`

Baseline main: `bd2402c5986ec912743436f06ba32ed026f49992`

Research reference: `05e191d6242e009c7842593190942a121ad23d37`

Current implementation: `e602287cbf1ae73e54e06bac5376d0f1f9130fc0`

This candidate implements only Sprint 1 discovery, clarity, source attribution and bounded refresh UX. It does not deploy, change the scheduler, change Worker configuration, access subscribers, or send notifications.

## Completed requirements

- Current Conditions is the first substantive dashboard content after the application orientation.
- Existing Portland observations, official hazards, nearby weather, and NOAA/NDBC measurements are summarized in a compact source-labelled overview.
- NDBC buoy 44007 significant wave height, dominant period, direction and water temperature are visible in the primary Sea Conditions card.
- Offshore measurements retain their observation time, units, directional meaning, freshness rules and explicit offshore/not-local-beach wording.
- Pressure and pressure trend remain available under Advanced Buoy Measurements.
- Coastal Briefing retains fixed Past 24 Hours, Compared With 24 Hours Ago, Next 24 Hours and Next 72 Hours windows.
- Existing Portland flood thresholds remain 12.0, 13.0 and 14.0 ft MLLW and remain Portland-only.
- Manual Refresh now uses the existing deduplicated verified-publication client in place; the existing atomic activation, SHA-256 validation and whole-publication LKG path remain authoritative.
- A full page reload remains an explicit recovery path when live feeds stay unavailable.
- Existing camera, history, tides, charts, alerts, notifications, EastCast, Camp Ellis and data export surfaces remain present.

## Outstanding requirements and limitations

- Physical iPhone Safari/PWA safe-area, audio, install and background behavior remain unverified in the Linux execution environment.
- Live notifications were not sent or verified.
- The 72-hour production reliability cohort remains collecting and is not an acceptance pass.
- User research was not repeated; the supplied research checkpoint remains design guidance.

## Tests performed

- New deterministic current-condition formatting and measurement-specific freshness tests.
- Existing Python and Node regression tests, frontend architecture, publication integrity and artifact validation.
- Pinned Chromium responsive/accessibility at 320, 375, 390, 430, 768 and 1440 px.
- Pinned Chromium tide/OFS and fixed-window briefing at desktop and mobile widths.
- Pinned Chromium weather-alert, Camp Ellis and EastCast suites.
- Local assembled artifact checks for required files, references, JSON schemas and critical data contracts.

## Evidence

After screenshots: `evidence/sprint1/product-375.png`, `evidence/sprint1/product-390.png`, `evidence/sprint1/product-1440.png`.

Before reference: `docs/next-generation/evidence/browser/sacocast-390.png` and `docs/next-generation/evidence/browser/sacocast-1366.png` from the verified research baseline. These are reference captures, not physical-device evidence.

## Next actions

Run the complete `bash scripts/validate-local.sh`, review the final diff and commit. Push this isolated branch only after the owner approves repository push access. Do not merge or deploy until the 72-hour operational acceptance is passed and the owner separately authorizes production release.
