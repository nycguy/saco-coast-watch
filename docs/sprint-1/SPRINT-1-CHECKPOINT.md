# SacoCast Sprint 1 Checkpoint

## Scope

Implementation branch: `implementation/sacocast-s1-discovery-clarity`

Baseline main: `bd2402c5986ec912743436f06ba32ed026f49992`

Research reference: `05e191d6242e009c7842593190942a121ad23d37`

Implementation candidate: `2232e76f6510a4c0951e90be25d790f2fc7ba7b1`

Validation checkpoint: documentation update on top of `6f3ea07ec4da3fb03e1012d6256af4dbf32d7f14`.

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

## Final validation result

`bash scripts/validate-local.sh` passed on 2026-12-11 UTC using Playwright 1.60.0, Pillow 11.3.0 and managed Chromium 148.0.7778.96. The initial attempt was blocked before browser execution by the Cloud sandbox's local socket restriction and absent browser binary; the rerun used the approved validation environment and passed end to end.

- Python: 194 tests, 0 failures.
- Node/Worker: 250 tests, 0 failures.
- JavaScript syntax checks: all repository JS/MJS files and `push-sw.js` passed.
- Artifact: `dist` assembled; required-file, reference, schema and critical-contract validation passed.
- Browser smoke: map, tide/OFS + Coastal Briefing, responsive/accessibility product, weather alerts, Camp Ellis, EastCast and mocked push UI all passed.
- Responsive/accessibility coverage: 320, 375, 390, 430, 768 and 1440 px; disclosure keyboard interaction, focus restoration, touch target sizing, reduced motion, 200% text enlargement, stale/missing/partial states and chart source-time labeling passed.
- Publication, refresh/recovery, Coastal Briefing, tide/Camp Ellis, marine observations, EastCast, camera/history archive and mocked notification coverage passed through the deterministic suites above.
- The expected mocked provider-503 diagnostic was isolated correctly; the suite still completed with 250/250 passing tests.

## Visual review

The final rendered product was compared with the supplied research baseline. The candidate adds a top Current Conditions summary, promotes Sea Conditions discovery, exposes 44007 wave metrics with source time and offshore/not-local wording, keeps the fixed-window briefing compact, and makes unavailable/stale feeds explicit. Existing charts, tide/CSV/calendar controls, cameras/history, alerts, EastCast, Camp Ellis and source links remain discoverable. No justified presentation defect remained after the six-width review.

Durable final captures:

- `evidence/sprint1/product-375.png`
- `evidence/sprint1/product-390.png`
- `evidence/sprint1/product-1440.png`

Reference captures:

- `docs/next-generation/evidence/browser/sacocast-390.png`
- `docs/next-generation/evidence/browser/sacocast-1366.png`

The reference captures are from the verified research baseline and are not physical-device evidence.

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

## Release status and evidence

- Final candidate is ready for independent review and isolated branch release preparation.
- Production `main` remains unchanged at `bd2402c5986ec912743436f06ba32ed026f49992`; no production workflow, scheduler, Worker, Cloudflare setting, subscriber record or notification was touched.
- Shell-only production rollback remains the prior approved Pages application revision. Do not roll back data-delivery or ops-validation history, and do not deploy until the 72-hour cohort is accepted and the owner separately authorizes release.
- Physical iPhone Safari/PWA safe-area, audio, install and background behavior remain owner acceptance tests.
- Live notifications remain untested by design.

## Next actions

The validation and visual review above are complete. Commit and push this isolated branch, verify the exact remote SHA, then create the Sprint 2A branch from that validated SHA. Do not merge or deploy until the 72-hour operational acceptance is passed and the owner separately authorizes production release.
