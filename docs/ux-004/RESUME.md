# UX-004 resume checkpoint

**Task:** UX-004 · Unified Hybrid Coastal Intelligence Experience  
**Branch:** `implementation/coastal-platform-hybrid-ux`  
**Implementation commit:** `6a9821f`  
**Checkpoint date:** 2026-12-12

## Completed

- Built one unified mobile-first shell under `ux-004/` using Signal Board, Coastal Outlook, Coastal Atlas, Evidence Ledger, Science and Monitor task surfaces.
- Added pure integration helpers and deterministic scientific guardrail tests.
- Added assembled Playwright/axe browser evidence and responsive screenshots.
- Added preservation matrix and adapter integration contract.
- Kept production route, `dist/`, Worker/D1, schedules, subscribers and notification delivery unchanged.

## Verified

- Python deterministic suite: 315 passed.
- Node/Worker suite: 266 passed.
- UX-004 unit suite: 5 passed.
- UX-004 browser suite: passed at 320/375/390/430/768/1440 px, no horizontal overflow, six interaction paths, axe zero critical/serious/moderate violations.
- Desktop/mobile evidence: `docs/ux-004/evidence/`.

## Known limit

`scripts/verify_site_artifact.py dist` remains blocked by the pre-existing legacy `dist/data/coastal-intelligence.json` and `dist/data/locations/v1.json` schema mismatch. UX-004 is intentionally not copied into or used to rewrite `dist/`.

Physical iPhone Safari/VoiceOver, participant testing, launch geography, camera rights, notification policy and research-model publication remain gated decisions.
