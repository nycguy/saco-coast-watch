# SacoCast UNE coastal data acquisition summary

Run date: 2026-12-11. This is a research and qualification handoff. No production application, main branch, Cloudflare Worker, D1 database, subscriber record, notification, schedule, or acceptance cohort was modified.

## Result

The cloud browser reached both requested UNE sources:

- UNE Marine and Environmental Monitoring: `https://data.iceandclimate.org/`
- UNE public Box repository: `https://une.app.box.com/s/6gm2pq078kwrdsxzy94zenltzu4gppmy`

Box showed 3,876 items totaling 8,393,620,655 bytes, approximately 7.8 GiB, including 3,082 daily CSV files, five radar monthly CSV files, documentation, images, and other records. The Box count is not an observation count and does not prove continuous coverage.

Actual representative UNE files were acquired and SHA-256 hashed for nine stations or station groups. The acquired subset includes original README and metadata files, wave buoy CSVs, weather observations, marsh tide observations, radar monthly CSVs, and four BlueSonde water-quality buoy CSVs. The complete Box archive was not copied locally because the raw backup alone is approximately 7.68 GB.

Actual public government data were acquired as well:

- USGS Camp Ellis gage height, 2016 through 2026, 932,419 observations in 11 yearly JSON chunks after following OGC API pagination. Native units are feet in the USGS gage-height series. No conversion to MLLW was applied.
- NOAA Portland observed water levels and astronomical predictions, January 8 through January 16, 2024, 2,160 points in each series. Observed and predicted values were requested in MLLW.
- USGS Saco River discharge at Cornish, 2024, with the January 2024 subset analyzed.
- NCEI/NDBC station 44007 January 2024 netCDF file, including wave parameters, directional spectra, wind, gust, direction, and pressure.

## Initial scientific findings

For January 8-16, 2024:

- NOAA Portland observed water level peaked at 14.572 ft MLLW on January 13 at 17:06 UTC.
- Portland exceeded the supplied 12.0 ft, 13.0 ft, and 14.0 ft thresholds for approximately 7.1, 4.8, and 1.6 hours respectively within the bounded window.
- Portland astronomical predictions peaked at 11.202 ft MLLW. The difference demonstrates a large meteorological component, but the exact residual requires a formally documented calculation and datum/quality treatment.
- Camp Ellis native USGS gage height peaked at 9.43 ft on January 13 at 17:00 UTC. This value cannot be compared numerically with Portland MLLW thresholds until the Camp Ellis measurement reference is established.
- NDBC 44007 significant wave height reached 6.982 m in the storm window, with a peak period of 14.815 s. It is offshore guidance, not a direct breaking-wave measurement at Camp Ellis or another beach.

## What is ready for Codex

The `scripts/` directory contains bounded, resumable acquisition and profiling code. The tables and reports in this directory separate source inventory, raw files, profiles, derived analysis, permissions, limitations, and integration requirements. A research branch was prepared separately from the authorized Campaign III implementation commit when GitHub access was available.

## Important limits

UNE historical instruments did not exist for January 2024, so no UNE buoy, Ram Island weather station, radar, or BlueSonde observation is being represented as having observed that event. NDBC and USGS are independent comparison sources. NDBC historical standard-file access was blocked by a NOAA CloudFront 403 in the cloud browser, but the official NCEI archive provided the January 2024 netCDF file through its public HTTPS data path.
