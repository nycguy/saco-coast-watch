# SacoCast coastal terrain and flood modeling research

This is an isolated research handoff for coastal terrain, hydraulic connectivity,
road elevation and static flood-scenario work. It is not production SacoCast
code and it has not been deployed.

Start with `01-OWNER-SUMMARY.md`, then review `02-GEOSPATIAL-SOURCE-INVENTORY.csv`,
`05-VERTICAL-DATUM-ASSESSMENT.md`, `08-ROAD-ELEVATION-ANALYSIS.md`,
`09-HYDRAULIC-CONNECTIVITY-METHODOLOGY.md`, and `21-CODEX-HANDOFF.md`.

Phase II Pilot 01 outputs are documented in `24-PHASE-II-PILOT01.md`.
The reproducible processing sequence is in `23-RESUME.md` and creates the
authoritative Saco Pilot 01 AOIs, native 1 m terrain collar, native road
profiles and source-separated six-inch connectivity scenarios.

Raw acquisitions are intentionally excluded from the GitHub checkpoint when
they are large. `06-GEOSPATIAL-ACQUISITION-MANIFEST.csv` and the SHA-256 files
identify the exact source URLs, bounded requests, file sizes and checksums.
The acquisition and processing scripts recreate the raw and derived products.

`prototype/index.html` is an isolated browser research prototype for browsing
the actual derived road profiles and static scenario summaries. Serve the
research package with `python -m http.server 8765` and open `/prototype/`.

All model outputs are experimental. A local NAVD88 scenario is not a Portland
MLLW observation, an issued forecast, a dynamic flood prediction, a road
closure, or confirmed structure flooding.
