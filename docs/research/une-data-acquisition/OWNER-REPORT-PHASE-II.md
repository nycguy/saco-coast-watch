# SacoCast / Coastal Intelligence Platform
# UNE Data Acquisition Phase II owner report

Run date: 2026-12-12. Research branch only. No production application,
`main`, active Campaign III branch, Worker, D1, subscriber, notification,
schedule or acceptance cohort was modified.

## A. Data acquisition

The three prior persistent handoff ZIPs were recovered from saved storage and
their hashes were verified. The live UNE Box root and documented public Box
download route were then revalidated. The route worked without credentials,
cookies or TLS bypass.

The requested processed P0/P1 UNE selection was acquired and profiled:

- 2,499 selected files, about 151 MB of downloaded content;
- 2,467 CSV files and 1,052,460 CSV rows;
- nine requested station or station groups;
- original offset-bearing Eastern timestamps and file checksums retained;
- daily Spotter backup not downloaded because its approximately 7.68 GB size
  was not justified before its incremental scientific value and permissions
  were established.

The government archives contain:

- USGS Camp Ellis: 932,430 raw features, 932,420 unique timestamps, 11 yearly
  chunks, 408,707,959 bytes, April 21, 2016 through December 12, 2026;
- NOAA Portland: 258 bounded monthly requests, 1,880,168 returned points,
  106,010,666 original-response bytes, April 1, 2016 through December 12,
  2026 for observed records;
- NDBC 44007: 43 available NCEI `cmanwx` monthly netCDF files, 66,927,539
  bytes, approximately October 2020 through April 2024. Eighty-nine requested
  months returned explicit 404 responses from that archive family and are
  recorded as unavailable.

## B. Portland historical analysis

The normalized archive contains 937,688 unique observed timestamps and
942,480 prediction points. The qualified event subset requires verified NOAA
quality and zero source data flags. It contains 921,179 Portland observations.

The detector identifies 98 individual Portland threshold episodes and 54
descriptive 72-hour groups. These are not asserted to be a complete storm
catalog. Episodes are the appropriate unit for threshold duration and local
timing; the 72-hour groups are retained only as a transparent descriptive
cluster view.

Using the project station-scoped benchmarks:

- minor: 12.0 ft MLLW;
- moderate: 13.0 ft MLLW;
- major: 14.0 ft MLLW.

There were 98 episodes above 12 ft, seven episodes with a duration above 13
ft, and one episode with a duration above 14 ft. The highest qualified
observation was 14.572 ft MLLW on January 13, 2024. The largest matched
observed-minus-predicted departure was 4.023 ft. These counts are descriptive
for the acquired interval and method, not a long-term frequency trend.

Durations use a sampled left-endpoint convention with a nominal six-minute
interval. Long gaps terminate an episode. No interpolated threshold crossing
time is represented as measured fact.

## C. Camp Ellis analysis

The complete recovered USGS record contains 932,420 unique observations after
ten overlapping chunk-boundary duplicates are removed. There are 916,935
Approved observations and 15,495 Provisional observations in the raw archive;
the normalized qualified subset contains 916,855 unique Approved observations
with no qualifier.

The source label is `feet above NAVD88, radar`. That label does not by itself
establish an authoritative conversion to Portland MLLW. The exact gage
measurement reference relationship remains unresolved, so the analysis keeps
Camp Ellis in native feet and uses timing, ranks, standardized anomalies and
within-station comparisons only. The highest native value in this archive is
9.43 ft.

The archive supports descriptive cross-station timing, but not an absolute
elevation difference or a validated Camp Ellis prediction model. A full
independent relationship model, wave-conditioned model and out-of-sample test
remain future work.

## D. January 2024 reconstruction

The benchmark calculations were reproduced from actual NOAA, USGS, NDBC and
recovered discharge records.

January 10:

- Portland peak: 13.834 ft MLLW at 13:42 UTC;
- prediction at peak: 9.884 ft MLLW;
- departure at peak: 3.950 ft;
- sampled duration above 12 ft: 3.1 hours;
- Camp Ellis native peak: 8.53 ft at 14:18 UTC, 36 minutes later;
- NDBC 44007 significant wave height maximum in the calendar-day window:
  6.982 m at 11:10 UTC;
- NDBC peak period maximum: 12.121 s;
- NDBC wind speed range: 4.6 to 20.1 m/s; gust range: 7.2 to 27.9 m/s;
- NDBC sea-level pressure range: 97852 to 101972 Pa.

January 13:

- Portland peak: 14.572 ft MLLW at 17:06 UTC;
- prediction at peak: 11.202 ft MLLW;
- departure at peak: 3.370 ft;
- sampled duration above 12, 13 and 14 ft: 3.6, 2.7 and 1.6 hours;
- Camp Ellis native peak: 9.43 ft at 17:00 UTC, six minutes earlier;
- NDBC significant wave height maximum: 6.640 m at 17:40 UTC;
- NDBC peak period maximum: 12.121 s;
- NDBC wind speed range: 4.9 to 18.8 m/s; gust range: 6.4 to 27.8 m/s;
- NDBC sea-level pressure range: 98262 to 102082 Pa.

Across January 8-16, the qualified Portland series was above 12 ft for about
7.1 sampled hours, above 13 ft for about 4.8 hours and above 14 ft for about
1.6 hours. Cornish discharge records were recovered for context; their maximum
in the January 2024 source window was 5,930 cfs on January 14 at 04:30 UTC.

These are measured conditions and source-record timing. The documented-impact
register separates official or local reports from inference and does not claim
that a threshold exceedance alone proves damage.

## E. UNE monitoring

The acquired station groups are:

- Spotter_RamIsland: 411 CSV files, 74,814 rows;
- Spotter_BiddefordPool: 317 files, 57,524 rows;
- Ram_Island weather: 475 files, 261,354 rows;
- Radar_RamIsland: five monthly files, 1,603 rows;
- Marsh: 595 files, 539,721 rows;
- BlueSonde_JordanPoint: 241 files, 42,830 rows;
- BlueSonde_OOB: 123 files, 21,783 rows;
- BlueSonde_WoodIsland: 188 files, 33,053 rows;
- BlueSonde_GRB: 112 files, 19,778 rows.

Observed ranges are station-specific, generally beginning in 2025 or 2026.
The profiles retain variable names, units where supplied, timestamp offsets,
intervals, duplicate counts and field-level QC counts. QC fields are
variable-specific; older files without QC columns are not automatically
promoted to qualified operational data. No post-2024 UNE instrument is treated
as an observer of January 2024.

This phase did not establish a validated local-to-offshore transformation,
breaking-wave estimate, runup estimate, overtopping estimate or inundation
model. The NDBC wave record is offshore and should remain labeled as such.

## F. Historical warning intelligence

The event catalog, January reconstruction, documented-impact register and
transparent analog-ranking prototype are included in the analysis and software
handoff. The prototype compares only explicitly supplied numeric features using
feature-by-feature scaled absolute distance. Missing features are omitted from
the comparison; no probability, damage score or causal claim is produced.

Evidence-supported future briefing indicators include observed Portland level,
predicted astronomical tide, observed departure, observed local and offshore
wave height and period, wind and pressure, threshold duration and repeated
elevated tidal cycles. Forecast versions of those indicators require archived
issued forecasts and cannot be substituted with retrospective model output.

Official NWS alerts remain authoritative. Experimental indicators such as
nearshore transformation, runup, overtopping, beach vulnerability and
antecedent erosion require additional data and validation. No composite risk
threshold was invented, and no historical similarity is presented as a damage
guarantee.

## G. Engineering

Research-only tools added or improved include:

- resumable, bounded UNE Box acquisition with inventory reuse, SHA-256,
  partial-file handling and explicit access-denied behavior;
- resumable USGS Camp Ellis yearly acquisition;
- bounded monthly NOAA Portland observation and prediction acquisition;
- bounded NCEI/NDBC netCDF acquisition with explicit 404 accounting;
- UNE and NDBC archive profilers;
- quality-aware historical event and threshold-duration analysis;
- transparent historical analog ranking prototype;
- deterministic regression tests for access denial, reuse, timestamp handling,
  missing gaps, cluster timing and analog ranking.

The full repository test suite passed: 318 tests in 24.546 seconds. The local
validation script and the final research checkpoint results are recorded with
the GitHub commits reported after this document is checkpointed.

## H. Durable deliverables

Nine portable packages were prepared outside Git history:

- Package A: UNE metadata and documentation;
- Package B: UNE wave observations;
- Package C: UNE weather and radar;
- Package D: UNE marsh and BlueSonde observations;
- Package E: USGS Camp Ellis archive;
- Package F: NOAA Portland archive and normalized product;
- Package G: NDBC/NCEI 44007 archive and profiles;
- Package H: analysis, event catalog and January reconstruction;
- Package I: acquisition software, tests, schemas and integration documents.

Each package has a README, provenance, coverage, schema/units, QC policy,
licensing status and SHA-256 checksum list. The raw archives are not committed
to GitHub. The final owner response supplies the persistent saved-file links
and package hashes after the package uploads complete.

## I. Codex handoff

Use `PHASE-II-INTEGRATION-HANDOFF.md` for selective integration. Do not merge
this research branch wholesale. Keep raw archives outside the application
runtime and create a compact, versioned summary publication only after UNE
rights are resolved and the data contract is reviewed.

The minimum SacoCast product is current qualified local observations,
station-scoped Portland threshold summaries, selected benchmark events and
freshness/provenance states. The next-generation platform may add separate
products for event catalogs, wave features, analog candidates, impacts and
forecast verification. Mobile clients should request summaries and bounded
event detail, not millions of raw records.

Remaining blockers are UNE republication terms, Camp Ellis absolute datum
relationship, a fuller NDBC archive strategy, a complete event-by-event impact
catalog, and an eligible issued-forecast archive for verification.

## J. Execution

The measurable active execution recorded for the final local test run was about
25 seconds for 318 tests. The broader acquisition and analysis work was
performed in bounded tool sessions; the platform does not provide a reliable
wall-clock total for all prior activity, so no 12-hour runtime claim is made.

Execution concluded after the requested priority archives, reproducible
analysis, scientific limitations, packages and research checkpoint were
completed. The remaining work is explicitly listed above and can continue from
the research branch and package manifests without reacquiring the verified
archives.

