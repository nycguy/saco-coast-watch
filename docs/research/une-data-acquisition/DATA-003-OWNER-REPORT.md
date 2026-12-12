# DATA-003: Durable Historical Archive Recovery and Reacquisition

Date: 2026-12-12 UTC  
Repository: `nycguy/saco-coast-watch`  
Branch: `research/une-data-acquisition`  
Task: `DATA-003`

## Result

DATA-003 completed its registered recovery and validation scope. The Phase II
historical packages were recovered from persistent prior handoff artifacts,
validated against their recorded SHA-256 values, and preserved in the private
SacoCast Research Data Google Drive repository. No missing priority package
required live reacquisition. The registered source scripts and raw archives
were then used to reproduce the historical event catalog and January 2024
benchmark.

The public branch contains only permission-cleared documentation, hashes and
derived verification results. Private Drive object identifiers are retained in
the private `DATA-003-DRIVE-MANIFEST.json` and are intentionally omitted here.

## Durable recovery

Twelve recovered packages totaling 169,530,694 bytes were preserved. They
include the UNE priority packages, raw USGS Camp Ellis archive, raw NOAA
Portland archive, raw NDBC 44007 archive, historical analysis products,
January 2024 evidence, and the prior UNE handoff bundles.

The archives were divided into 17 ordered private Drive chunks. The largest
chunk is exactly 20 MiB, 20,971,520 bytes. Every chunk was independently
downloaded through the Drive handoff path and matched its local byte count and
SHA-256. Every archive was reassembled from the retrieved chunks, matched its
full archive byte count and SHA-256, and passed ZIP or TAR integrity testing.

Durable private records:

- `DATA-003-DRIVE-MANIFEST.json`: complete ordered chunk list, private Drive
  file identifiers, sizes, per-chunk hashes, archive hashes and retrieval
  status.
- `DATA-003-SHA256SUMS.txt`: archive and chunk checksum ledger.

The public hash-only record is
`docs/research/une-data-acquisition/DATA-003-PUBLIC-MANIFEST.json`.

## Reproduced historical catalog

The registered `analyze_historical_events.py` was run against the recovered
raw NOAA and USGS archives. The rebuilt JSON and CSV catalog files match the
recovered catalog byte-for-byte.

| Measure | Result |
| --- | ---: |
| NOAA Portland unique observations | 937,688 |
| NOAA Portland qualified observations | 921,179 |
| NOAA Portland predictions | 942,480 |
| USGS Camp Ellis raw features | 932,430 |
| USGS Camp Ellis unique timestamps | 932,420 |
| Portland 12-ft threshold episodes | 98 |
| Descriptive 72-hour clusters | 54 |
| Highest qualified Portland observation | 14.572 ft MLLW |
| Highest matched departure | 4.023 ft |
| Highest Camp Ellis native value | 9.43 ft |

The recovered and rebuilt catalog SHA-256 values are identical:

- JSON: `167a52ba4c0fd9881a23ddf3867c999e6a65833d11b820808991e05d1da720c1`
- CSV: `f9090b1ea0818ec5a53592e618a52442254b6594e63837f28193725c522034ca`

## January 2024 benchmark reproduction

The benchmark was recomputed directly from the recovered raw NOAA, USGS and
NDBC files for 2024-01-08 through 2024-01-16 UTC. It matches the recovered
January reconstruction.

| Date | Portland peak | Camp Ellis native peak | NDBC maximum significant wave height |
| --- | --- | --- | --- |
| 2024-01-10 | 13.834 ft MLLW at 13:42Z; prediction 9.884 ft | 8.53 ft at 14:18Z | 6.9816198349 m at 11:10Z |
| 2024-01-13 | 14.572 ft MLLW at 17:06Z; prediction 11.202 ft | 9.43 ft at 17:00Z | 6.6402997971 m at 17:40Z |

The corresponding Portland departures are 3.95 ft and 3.37 ft. NDBC peak
period reached 12.1211996078 seconds on both dates. The benchmark preserves
the source distinctions: Camp Ellis is native gage height and is not compared
absolutely with Portland MLLW; NDBC values are offshore observations.

## Source and scientific boundaries

- Existing priority packages were recovered before considering acquisition.
- No additional live source acquisition was performed because no registered
  priority bytes were missing after recovery.
- The full all-station UNE Box backfill and raw Spotter backup remain gated by
  redistribution permissions and scientific-value review.
- The UNE data remain private. No restricted UNE records were published to
  GitHub or a public SacoCast endpoint.
- Portland thresholds remain station-scoped at 12.0, 13.0 and 14.0 ft MLLW.
- Camp Ellis datum relationship remains unresolved; no conversion was applied.
- The NDBC archive family has explicit missing months; missing files are
  recorded as unavailable, not as zero observations.
- No production application, main branch, deployment, Worker/D1 state,
  subscriber data, notification, schedule or acceptance cohort was changed.

## Verification record

Machine-readable results are in
`docs/research/une-data-acquisition/DATA-003-REPRODUCTION.json`.

The task branch checkpoint updates the current Phase II resume evidence and
records the exact verified artifacts, tests, limitations and next task.
