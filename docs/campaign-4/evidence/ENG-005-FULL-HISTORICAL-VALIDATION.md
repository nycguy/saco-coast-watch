# ENG-005 Full Historical Validation

Validated on `implementation/coastal-platform-campaign-4` on 2026-12-12. The recovered raw archives were read outside the repository and only public-safe derived products were committed. Restricted UNE packages were not read, copied, or published.

## Independent recovery and integrity

The private DATA-003 manifest was retrieved from the authorized research Drive and used only to verify the eligible archive chunks. Seven chunks were independently downloaded and SHA-256 verified:

| Package | Chunk | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| NOAA Portland | f000 | 20,971,520 | `ae4c1b06981271b0416b80ee7ba45e2c3aa82efe6985c4f64daf2d24e778eab6` |
| NOAA Portland | f001 | 1,931,462 | `9498b282567c5baee1e3400ffb14537382d1a75d1650e8bf30045e9ea5ed9f37` |
| USGS Camp Ellis | e000 | 20,971,520 | `eed2186fcd6ac88773d6aa2fdc1f546ea399deb44da51b590a7fea1c34e237d5` |
| USGS Camp Ellis | e001 | 13,432,298 | `898301c241703579e9f3d89243d2fc16e49f6cf35e3e3c36feab1316ebffd782` |
| NDBC 44007 | g000 | 20,971,520 | `282fc31a7fa610b175688ce5cf91deec49235180911140c96fad3edbcfde8136` |
| NDBC 44007 | g001 | 20,971,520 | `1280bf562b0e381439d12a348889e421b12c94f4543ddfbd8da9755708944464` |
| NDBC 44007 | g002 | 3,576,401 | `4b49531342d461ee4e60629d3fc8625be0b8b6ecf04aedb9f58c12b950260c28` |

Reassembled archive hashes also matched the manifest: NOAA `692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b`, USGS `ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7`, and NDBC `49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8`. TAR integrity and extraction passed. No raw archive is stored in Git.

## Reproduced full products

The deterministic builder `scripts/build_full_historical_intelligence.py` produced:

- NOAA Portland: 937,688 unique observations, 921,179 qualified observations, and 942,480 astronomical predictions.
- USGS Camp Ellis: 932,430 raw features, 932,420 unique timestamps, and 916,855 qualified native observations.
- NDBC 44007: 19,983 valid wave records from 43 available cmanwx files. Missing months remain unavailable, not zero.
- Portland detector: 98 equality-inclusive threshold episodes and 54 descriptive 72-hour clusters.
- Export: 2,832,571 gzip CSV rows, 21,656,963 compressed bytes, SHA-256 `8f5bc85ab258e5efb79b5a975c2659e0fe868729559ab85bf057dc9a512d8612`.

The export includes measured Portland and Camp Ellis observations, all Portland astronomical predictions, and NDBC wave observations with source role, quality state, unit, vertical reference, and source-file fields. The manifest explicitly asserts `restricted_une_included: false`.

## January 2024 independent benchmark check

Recomputed directly from the recovered archives, independently of the compact DATA-003 report:

| UTC date | Portland observed peak | Portland prediction | Camp Ellis native peak | NDBC maximum significant wave height |
| --- | --- | --- | --- | --- |
| 2024-01-10 | 13.834 ft at 13:42 | 9.884 ft | 8.53 ft at 14:18 | 6.98162 m at 11:10 |
| 2024-01-13 | 14.572 ft at 17:06 | 11.202 ft | 9.43 ft at 17:00 | 6.64030 m at 17:40 |

Camp Ellis remains source-native USGS gage height and is not converted to, subtracted from, or compared numerically with Portland MLLW. NDBC is an offshore wave observation and is not a shoreline breaking-wave estimate.

## Verification

- Targeted historical, contract, and artifact tests: 15 passed.
- Platform browser smoke: passed with system Chromium 156 at 390/1440 and the intermediate responsive widths; source-failure isolation and last-known-good checks passed.
- Offline artifact: 27 JSON datasets plus the separately downloadable gzip CSV; no production route, Worker, D1, main branch, or deployment was changed.
- UNE restriction: no UNE raw or private Drive identifier appears in the public-derived products.

Remaining scientific limits are intentional: Camp Ellis-to-MLLW datum conversion is unresolved, NDBC availability is partial, descriptive episodes are not storm identities or return-period estimates, and UNE reuse authorization remains unresolved.
