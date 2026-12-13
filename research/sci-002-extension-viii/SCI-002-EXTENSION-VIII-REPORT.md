# SCI-002 Extension VIII report

## Status

The first Extension VIII checkpoint adds a reproducible archive-wide Portland climatology and event-atlas product. It uses the already recovered and qualified DATA-003 archive, so no completed acquisition was repeated. The work remains research-only and does not alter production or deployment inputs.

## Archive-wide results

The normalized Portland archive contains 937,688 observation rows and 942,480 prediction rows from 2016-04-01 through 2026-12-12. The median sample interval is six minutes. The qualified observation subset contains 921,179 rows, or 98.2394% of the raw observation rows. The annual span diagnostic is explicitly bounded by each year's first and last available timestamp and is not a full-calendar completeness claim.

The retained 98-episode, 54-cluster catalogue yields the following descriptive distribution:

| Quantity | Minimum | Median | P90 | Maximum |
|---|---:|---:|---:|---:|
| Portland peak, ft MLLW | 12.000 | 12.207 | 12.701 | 14.572 |
| Departure at peak, ft | 0.188 | 0.837 | 1.925 | 3.950 |
| Duration above 12 ft, hours | 0.1 | 0.95 | 1.9 | 3.6 |

Seven episodes reached at least 13 ft MLLW and one reached at least 14 ft MLLW. The maximum qualified water level remains the previously qualified January 13, 2024 episode. Maximum departure at the episode peak is a different record from maximum water level and is not substituted for it.

The descriptive time partition contains 72 episodes in 2016-2023 and 26 in 2024-2026. It is reserved for future calibration/validation separation and does not support a model, trend, return period, or probability claim.

## Scientific boundaries

- Portland thresholds remain 12/13/14 ft MLLW.
- Camp Ellis observations remain native source-gage NAVD88 and are not transferred to Portland, compared as absolute levels, or used for Portland threshold classification.
- A threshold episode is not a spatial flood footprint, road closure, impact observation, or causal storm attribution.
- The catalogue uses the qualified prior detector: left-endpoint six-minute duration estimates, long-gap termination, and no interpolated threshold crossing.
- Missing, provisional, and nonqualified source rows remain represented in coverage and quality diagnostics rather than silently discarded.

## Cross-station and monitoring qualification

Camp Ellis contains 932,420 unique timestamps with 99.966979% overall six-minute grid coverage. The raw archive includes 916,935 approved and 15,495 provisional records, with provisional records concentrated in the 2026 tail. Portland and Camp Ellis have 932,420 exact timestamp pairs across 2016-04-21 through 2026-12-12.

After centering each station using its own median, Portland centered observed level and Camp Ellis centered native level have Pearson correlation 0.9984, which is consistent with shared low-frequency/tidal signal. Portland departure from the same-timestamp astronomical prediction versus Camp Ellis centered anomaly has Pearson correlation only 0.1259; the first-difference relationship is 0.0171. A month-and-six-minute-slot anomaly definition gives 0.1293 across 921,205 quality-qualified pairs, while a 24-hour rolling-median sensitivity gives 0.0172. The method sensitivity argues against a calibrated transfer function. Daily means produce a stronger descriptive relationship, but that does not establish datum transfer, causation, forecast skill, or spatial flood validation.

The January 2024 NDBC 44007 file contains 1,485 wave records out of 1,488 expected half-hour slots. QC-3 significant-wave-height values materially change storm maxima: January 10 is 6.982 m with all numeric values versus 3.507 m using QC-1 only; January 13 is 6.640 m versus 3.137 m. This is a qualification result, not an operational wave observation. A production policy would need to specify treatment of suspect records, and the compact product keeps the all-data versus QC-1 sensitivity visible.

## Road, terrain, and infrastructure exposure

The AOI road network contains 224 intersection-noded nodes, 238 edges, and 7,231.825 m of clipped centerline. Endpoint topology is unchanged from 0.001 m through 2 m snapping tolerance and changes at 5-10 m; 0.5 m remains a defensible research tolerance. Graph articulation and bridge results are candidates only, not closure or emergency-access determinations.

Native centerline terrain checks reproduce the disputed values as raster-derived ground observations: Eagle Avenue 2.680 m / 8.793 ft NAVD88, Island View Avenue 2.900 m / 9.514 ft NAVD88, and Island View Street 3.540 m / 11.614 ft NAVD88. They are not surveyed pavement crowns, low pavement points, or cross-sections, so the pavement qualification gate remains open.

Exact building scenario unions are now available from the authorized response. HAT intersects 2 buildings and 132.932 m²; HAT + 1.6 ft intersects 16 buildings and 843.772 m²; HAT + 3.9 ft intersects 112 buildings and 11,399.097 m². These are geometric scenario intersections only and do not infer depth, damage, occupancy, criticality, or closure.

Recovered NOAA ENC protective geometry includes one AOI-intersecting breakwater, but HEIGHT, VERDAT, VERACC, and VERLEN are null. No crest, overtopping, splashover, or protective-performance claim is supported.

## Additional authoritative route

The USACE New England District Maine Navigation Projects page was identified as a genuinely new route advertising Saco River XYZ ASCII bathymetry. A single bounded direct retrieval returned HTTP 403 in this execution environment. No repeated request, raw file claim, or data ingestion followed. This route remains a candidate for future retrieval and does not close the continuous-bathymetry gate.

## Handoff and remaining gates

ENG-009 may consume the compact JSON/CSV for isolated schema and research-review work only. The remaining scientific gates include sensor-zero continuity, 2018 spatial high-water-mark materialization, continuous modern bathymetry, MGS accuracy and redistribution permissions, pavement qualification, protective-structure crest evidence, forecast identity/skill qualification, and dynamic-model prerequisites. No external correspondence was sent.

## Reproducibility

The calculation is implemented in `scripts/archive_wide_analysis.py`, plotted by `scripts/plot_archive_wide.py`, and covered by deterministic tests in `tests/test_archive_wide_analysis.py`. The output embeds input byte counts and SHA-256 values.
