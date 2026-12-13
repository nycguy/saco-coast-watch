# SCI-002 S2 quantitative reproduction

The analysis was run only from the supplied normalized Portland and Camp Ellis
archives, `ndbc-profiles.json`, and `january-2024-reconstruction.json`. No
datum conversion, forecast-skill test, causality claim, external
correspondence, or repository edit was performed.

## Reproduced metrics

| Measure | Result |
|---|---:|
| Portland rows | 937,688 |
| Portland qualified q=v/all-flags-zero rows | 921,179 |
| Camp Ellis rows / unique timestamps | 932,420 / 932,420 |
| Camp Ellis Approved / Provisional | 916,925 / 15,495 |
| Camp Ellis Approved with no qualifier | 916,865 |
| Camp Ellis full-span missing six-minute slots | 308 |
| Camp Ellis gaps greater than six minutes | 31 |
| Longest Camp Ellis gap | 612 minutes |
| Strict cross-station pairs | 910,300 |
| Departure versus native Camp Ellis anomaly, Pearson r | 0.111988 |
| Same relationship, Spearman rho | 0.105096 |
| Best exploratory lag | 0 minutes, Camp minus Portland |
| Daily-mean Pearson r | 0.854350 |
| Complete 240-observation-day Pearson r | 0.893730 |
| Development 2016-2023 anomaly Pearson r | 0.102114 |
| Holdout 2024-2026 anomaly Pearson r | 0.139782 |

Seasonal anomaly Pearson r values were DJF 0.146547, MAM 0.173206,
JJA 0.092877, and SON 0.025303. The high centered observed-level
relationship, approximately 0.998, is retained as a shared low-frequency
signal and is not treated as datum transfer.

The January reconstruction independently reproduced the Portland peaks at
2024-01-10 13:42Z, 13.834 ft MLLW, and 2024-01-13 17:06Z, 14.572 ft MLLW.
Camp Ellis peaks remained native NAVD88 values at 8.53 ft and 9.43 ft,
respectively. The source records do not authorize cross-datum comparison.

## NDBC qualification boundary

The profile package confirms the January 2024 wave series uses 1,485 records
from 2024-01-01 00:10Z through 2024-01-31 23:40Z, with significant wave
height in metres, periods in seconds, and direction in degrees true north.
The reconstruction provides 48 wave records for the January 10 calendar-day
window and 47 for January 13, against 48 expected half-hour slots per day.

The supplied files contain QC variable names and aggregate nonmissing/masked
counts, but not the record timestamps, QC-code frequency tables, or raw
NetCDF arrays. Therefore QC1 versus QC3 exact record counts and the missing
January 13 timestamp cannot be independently reproduced from the supplied
inputs. The script records this as an explicit unresolved data requirement;
it does not infer QC status from extrema.

## Reproducibility

`results/s2-reproduction.json` and its independent rerun have identical
SHA-256 `69d98640c60ba4807501fb56d4e38223d046607b055753c2b277e1188a24cbda`.
The dependency-free runner reports three passing tests.
