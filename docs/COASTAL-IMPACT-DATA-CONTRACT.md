# Camp Ellis total-water forecast contract

`data/wave-runup.json` is a generated, independently delivered public dataset.
It has schema version 1 and is fetched from the NWS product endpoint by
`scripts/fetch_wave_runup.py` during each Pages refresh.

| Field | Contract |
| --- | --- |
| `generated_at` | UTC retrieval time |
| `source.issued_at` | NWS product issuance time, UTC |
| `source.product_id` | NWS product UUID when supplied |
| `site` | Single official Camp Ellis forecast point, not shoreline coverage |
| `measurement.units` | `ft MLLW` |
| `measurement.vertical_datum` | `Mean Lower Low Water (MLLW)` |
| `measurement.shef_parameter` | Raw RR9 parameter token, `HMIFEZ` |
| `measurement.time_increment` | Raw RR9 increment token, `DIH1` |
| `series[]` | Parsed hourly `{time, total_water_ft_mllw}` values only |
| `source_status` | `available`, `missing`, `malformed`, or `unavailable`; never normalizes failure to zero |

The browser permits an available snapshot only when its product collector time is
no more than four hours old. It labels the data as an official forecast rather
than an observation and does not calculate hazard classes from it.

Rollback is a regular Git revert of the coastal-impact commit. The old dashboard
does not request this dataset, and a failed new request leaves the panel in a
visible unavailable state rather than altering Portland gauge, tide, model,
alerts, camera, or notification behavior.
