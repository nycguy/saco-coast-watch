# SacoCast Inundation Explorer — local engineering report

Status: local implementation complete for the client architecture and deterministic contracts; scientific terrain publication remains blocked.

Date: 2026-12-31

## Scope completed locally

- Consolidated the study area, elevation range, datum, source fields, permanent-water policy, overlay sources and client contract in prototypes/inundation-explorer/config.json.
- Implemented exactly 97 scenarios from 11 ft through 15 ft NAVD88 at half-inch increments.
- Added mobile-friendly slider, scenario select, previous/next half-inch controls and 11/12/13/14/15 ft shortcuts.
- Replaced the 97-layer GeoJSON design with one compact terrain manifest and client-side cell screening.
- Excluded permanent mapped water by mask without requiring ocean connectivity.
- Added optional building, parcel and subject-property overlays.
- Added terrain click popups with screened depth proxy language.
- Added explicit fail-closed behavior when the authoritative terrain manifest is unavailable.
- Preserved the distinction between static elevation screening and actual flood forecasting.
- Added a synthetic fixture for deterministic tests. It is clearly not geographic or scientific evidence.

## Scientific gates still open

The real terrain manifest is intentionally unavailable in this checkout. Before any public result is published, independently verify and record:

- authoritative Maine LiDAR/DEM acquisition date and source metadata;
- NAVD88 vertical reference and stated accuracy;
- original classified LiDAR point-cloud availability and redistribution rights;
- permanent-water source retrieval and spatial QA;
- authoritative municipal building footprints and parcel rights/identity;
- road crown, gutter, catch-basin and driveway elevations;
- subject-property identifier and highlighting authorization;
- independent review of Ferry Beach and Camp Ellis coverage;
- mobile Safari behavior on the exact candidate artifact.

Bare-earth terrain alone cannot establish pavement, curb, drainage, driveway, hydraulic-barrier or property flood-depth behavior.

## Resource and release controls

- No GitHub Actions workflow was triggered, rerun, edited or added.
- No GitHub deployment, Pages publication, Worker/D1 change, paid service or external data acquisition was performed.
- Existing audit evidence showed 16 active inundation artifacts totaling 571,671,499 bytes; this local implementation creates no new artifacts.
- The compact manifest architecture is intended to avoid maintaining 97 separate GeoJSON layers. It was selected because its measurable benefit is one manifest plus client-side threshold rendering; scientific correctness remains dependent on the source grid and water mask.

## Verification

Passed:

- python3 -m unittest -v tests/test_inundation_explorer.py prototypes/inundation-explorer/test_compute_inundation.py
- node --check prototypes/inundation-explorer/app.js
- python3 -m py_compile prototypes/inundation-explorer/*.py
- git diff --check

The GIS regression test is skipped when optional rasterio is absent. Headless browser testing was attempted but the managed Chromium executable is not installed; local socket binding is also denied by the environment. No browser pass is claimed.

## Publication

No final public URL exists for this local candidate. The existing public prototype remains unchanged because publication was not authorized. The candidate is local-only pending scientific source closure, independent review and a separately authorized release path.

## Framework recommendation

The framework should require deterministic admission checks for current GitHub billing/runner/artifact usage and current included Codex capacity, plus a hard prohibition on hardcoded workflow run IDs and runtime workflow patches. Those controls should be applied across SacoCast and RoadCast. This report does not modify the authoritative engineering framework.
