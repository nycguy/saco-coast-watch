# Resume checkpoint

Checkpoint date: 2026-12-11.

## Completed

- Opened the UNE portal and public Box repository in the cloud browser.
- Verified live UNE station cards, public full-record links, Box public access, Box root totals, README, metadata-change log, and representative CSV preview.
- Acquired representative UNE source files for Camp Ellis, Biddeford Pool, Ram Island weather, marsh, Ram Island radar, Jordan Point, Wood Island, Old Orchard Beach, and Goose Rocks Beach.
- Acquired and profiled the complete paginated USGS Camp Ellis 2016-2026 record.
- Acquired USGS Cornish 2024 discharge, NOAA Portland January 2024 water levels and predictions, and NCEI/NDBC 44007 January 2024 netCDF.
- Produced source inventory, station registry, data dictionary, manifests, coverage, quality reports, and January analysis.
- Added reusable acquisition and profiling scripts.

## Exact local outputs

- Raw representative UNE data: `original/Spotter_RamIsland`, `original/Spotter_BiddefordPool`, `original/Ram_Island`, `original/Marsh`, `original/Radar_RamIsland`, and the four `original/BlueSonde_*` directories.
- Raw government data: `original/usgs-camp-ellis`, `original/usgs-cornish-discharge`, `original/noaa-portland`, and `original/noaa-ndbc-44007`.
- Profiles and analysis: `qualified/`.
- Scripts: `scripts/`.

## Resume order

1. Confirm the research branch commit and upload the small handoff documentation.
2. Acquire complete P0/P1 UNE history using station-specific bounded runs, not an uncontrolled 7.8 GiB download.
3. Retrieve and qualify remaining station documentation.
4. Add official storm-impact evidence and historical camera feasibility.
5. Complete datum research for Camp Ellis.
6. Add fixture-backed integration tests to the existing UNE ingestion contract.

## Protection status

No production or active implementation branch was modified. No deployment or merge was performed.
