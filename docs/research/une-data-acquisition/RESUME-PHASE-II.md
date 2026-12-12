# Phase II durable resume checkpoint

Checkpoint date: 2026-12-12.

## Repository state

- Branch: `research/une-data-acquisition`
- Research implementation commit created locally: `56bb499b8f2e6bcf3abe079cb1081b49161ec67e`
- Same research implementation published through the connected GitHub API as:
  `63e6eced2c3d2f6a471dd953fcab0239294530e1`
- Parent on GitHub: `960aca17b079aae7a8529251fa632e51daca0a63`
- `main` and `implementation/coastal-platform-campaign-3` were not modified.

## Evidence state

- Processed UNE P0/P1 archive: 2,499 selected files, 2,467 CSV files,
  1,052,460 CSV rows.
- USGS Camp Ellis: 932,430 raw features and 932,420 unique timestamps.
- NOAA Portland: 937,688 unique observations and 942,480 predictions.
- NDBC 44007: 43 available cmanwx monthly files; 89 explicit 404s retained in
  the request manifest.
- Derived analysis: 98 Portland threshold episodes and 54 descriptive clusters.
- Full repository tests: 318 passed.

## Persistent data packages

The nine packages below are saved in ChatGPT Library. The package SHA-256
values are the SHA of the downloadable package file:

| Package | SHA-256 |
| --- | --- |
| package-a-une-metadata.zip | `71390085968d3c4045d9d37dfc8e28bcea9cb0debe7670b2e67050f38c736d6e` |
| package-b-une-wave.zip | `b3e8bc73f0c08cf7ac32ed2ea67d3d3fab58d05f69be95dc2d42ee3275fe3113` |
| package-c-une-weather-radar.zip | `2de0cd82a49c74ef00f27989c0955f3f98d86197dc4d9988cb0719ac458eeafd` |
| package-d-une-marsh-bluesonde.zip | `093c11f630c7ec117f552df79505e2c41eedea271a24fe8245f957f2da6d471b` |
| package-e-usgs-camp-ellis.tar.gz | `ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7` |
| package-f-noaa-portland.tar.gz | `692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b` |
| package-g-ndbc-44007.tar.gz | `49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8` |
| package-h-analysis.zip | `9ec3255b00af41786425e93172f43261d0d7d98c2afa9a9d453582a7adabfd8f` |
| package-i-software.zip | `04a51407d5bf30644b81fb0332f8f65bacaad3c6326f3c411fe5a394d73e7e10` |

Library file IDs and package contents are listed in the owner handoff. Raw
archives are not in GitHub.

## Resume sequence

1. Read `OWNER-REPORT-PHASE-II.md`, `SCIENTIFIC-LIMITATIONS.md` and
   `PHASE-II-INTEGRATION-HANDOFF.md`.
2. Materialize the needed Library package and verify its package SHA-256.
3. Use the raw manifests and scripts for incremental updates; do not repeat
   the complete backfill unless a checksum or permission review requires it.
4. Resolve UNE rights and the Camp Ellis reference relationship before public
   redistribution or absolute local-to-Portland comparisons.
5. Keep future application work on the active implementation branch and make
   selective changes only after review.



## DATA-003 durable recovery checkpoint

Checkpoint date: 2026-12-12 UTC.

- Task status: completed for registered recovery, durable transfer, archive verification and historical reproduction scope.
- Twelve recovered packages totaling 169,530,694 bytes were preserved in private SacoCast Research Data Drive storage.
- Seventeen ordered Drive chunks were independently retrieved and verified. Maximum chunk size was 20,971,520 bytes.
- All 12 reassembled archive SHA-256 values matched the recovered package values and all ZIP/TAR integrity tests passed.
- Private manifest: `DATA-003-DRIVE-MANIFEST.json`; checksum ledger: `DATA-003-SHA256SUMS.txt`.
- Public report: `DATA-003-OWNER-REPORT.md`; machine evidence: `DATA-003-REPRODUCTION.json`; hash-only manifest: `DATA-003-PUBLIC-MANIFEST.json`.
- The registered historical analysis reproduced the catalog byte-for-byte: 937,688 Portland unique observations, 921,179 qualified observations, 942,480 predictions, 932,430 Camp Ellis raw features, 932,420 unique Camp Ellis timestamps, 98 Portland threshold episodes and 54 descriptive 72-hour clusters.
- The January 2024 benchmark was recomputed directly from raw NOAA, USGS and NDBC files and matched the recovered reconstruction, including the January 10 and January 13 Portland/Camp Ellis peaks and NDBC wave maxima.
- No live reacquisition was necessary after recovery. No production, main, deployment, Worker/D1, subscriber, notification, schedule or acceptance-cohort state changed.
- Remaining blockers are unchanged: UNE redistribution permissions, Camp Ellis datum tie to Portland MLLW, partial NDBC archive-family coverage, and broader local-impact evidence.

Next task: ENG-005 may integrate the qualified historical products after reviewing DATA-003 evidence. No production integration is authorized by this checkpoint.
