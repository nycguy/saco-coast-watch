# UNE data acquisition Phase II results

Run date: 2026-12-12. Research-only. No production application, main branch,
active implementation branch, Worker, D1, subscriber, notification, schedule,
or acceptance cohort was modified.

## Recovered and reacquired evidence

The previous handoff was recovered from persistent saved files and its three
ZIP SHA-256 values were verified before new acquisition:

- `research-handoff-une-portable.zip`
- `research-handoff-une-representative-data.zip`
- `research-handoff-january-2024-evidence.zip`

The live public UNE Box manifest and the documented public file-download route
were then reverified. The route resolved to a public Box download host without
credentials, cookies or TLS bypass.

The complete requested processed P0/P1 selection was acquired: 2,499 files,
approximately 153.6 MB, with 2,467 CSV files and 1,052,460 CSV rows. The
remaining 32 selected files are station documentation or non-CSV metadata.
The raw Spotter backup was not downloaded.

Station profile coverage in the acquired selection is approximately:

- Spotter_RamIsland: 411 CSV files, November 2025 through December 2026.
- Spotter_BiddefordPool: 317 CSV files, February through December 2026.
- Ram_Island: 475 CSV files, September 2025 through December 2026.
- Radar_RamIsland: five monthly CSV files, August through December 2026.
- Marsh: 595 CSV files, May 2025 through December 2026.
- BlueSonde_JordanPoint: 241 CSV files, April through December 2026.
- BlueSonde_OOB: 123 CSV files, August through December 2026.
- BlueSonde_WoodIsland: 188 CSV files, June through December 2026.
- BlueSonde_GRB: 112 CSV files, August through December 2026.

The processed archive contains offset-bearing Eastern timestamps. Profiles
retain original timestamps and file hashes. Quality-flag counts are
variable-field counts, not a claim that every row is independently qualified;
only documented good flags may enter a future operational qualified product.

## Complete government archive results

- NOAA Portland `8418150`: 258 monthly requests, 1,880,168 returned six-minute
  observation/prediction points, 106,010,666 original-response bytes.
- Portland unique observed timestamps: 937,688, April 1, 2016 through
  December 12, 2026. Predictions: 942,480 points. The normalized product
  retains all observations and a qualified event-detection subset.
- USGS Camp Ellis `432742070225401`: 932,430 raw features, 932,420 unique
  timestamps, April 21, 2016 through December 12, 2026. Ten duplicate
  timestamps occur at chunk boundaries.
- NCEI/NDBC `44007`: 43 actual `cmanwx` monthly netCDF files, 66,927,539 bytes,
  approximately October 2020 through April 2024. The other 89 requested
  months returned explicit 404 responses from this archive family and are
  recorded as unavailable, not as zero observations.

## Portland threshold catalog

Using verified Portland observations with zero source data flags, the current
derived catalog contains 98 individual Portland 12-ft MLLW threshold episodes
and 54 descriptive 72-hour clusters. The clusters are not a complete storm
catalog and are not a long-term trend estimate. Cluster and episode counts are
method-dependent and are retained separately in
`phase2-analysis/historical-event-catalog.json`.

The highest qualified Portland observation in the acquired archive is 14.572
ft MLLW on January 13, 2024. The maximum matched observed-minus-predicted
departure is 4.023 ft in the archive. The project thresholds remain station
scoped: minor 12.0 ft, moderate 13.0 ft and major 14.0 ft MLLW at Portland.

## January 2024 benchmark episodes

- January 10: Portland 13.834 ft MLLW at 13:42 UTC; Camp Ellis native peak
  8.53 ft at 14:18 UTC; offshore significant wave height 6.982 m at 11:10
  UTC; peak period 12.121 s within the calendar-day window.
- January 13: Portland 14.572 ft MLLW at 17:06 UTC; Camp Ellis native peak
  9.43 ft at 17:00 UTC; offshore significant wave height 6.640 m at 17:40
  UTC; peak period 12.121 s within the calendar-day window.

For January 8-16, the qualified Portland series is above 12 ft for about 7.1
sampled hours, above 13 ft for about 4.8 hours and above 14 ft for about 1.6
hours. The duration convention is explicitly documented as sampled and is not
an interpolated threshold-crossing duration.

The NDBC wind and pressure values are offshore station observations. They are
not local beach wind, breaking-wave, runup or overtopping measurements.

## Scientific boundaries

- Camp Ellis remains native and non-comparable in absolute elevation to
  Portland MLLW.
- A threshold episode is not the same thing as a storm, impact or forecast.
- Historical frequency is descriptive for the acquired interval and should
  not be presented as a statistically established trend.
- NDBC `cmanwx` availability is partial; the archive-family 404s do not prove
  station non-deployment or absence of alternate NDBC products.
- UNE instruments deployed after 2024 are not represented as observing the
  January 2024 events.
