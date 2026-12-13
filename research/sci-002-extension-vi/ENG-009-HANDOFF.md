# SCI-002 Extension VI handoff to ENG-009

Source branch: `research/coastal-science-campaign-2`  
Source checkpoint: `2daf200486ed6dd52ad6907f8de45906d4459d95`  
Maturity: research-only, incremental evidence qualification

## Consumable compact products

| Artifact | Qualified use |
| --- | --- |
| `results/operational-usgs-camp-ellis-addendum.json` | USGS Camp Ellis live-source contract, native NAVD88 method metadata and provisional snapshot adapter tests |
| `results/historical-usgs-sir-2020-5048-validation.json` | Independent official 2018 Camp Ellis event anchors, without spatial HWM claims |
| `results/noaa-h08258-datum-wording-audit.json` | Direct NOAA native datum wording audit for H08258/H93 |
| `results/aoi-infrastructure-exposure.json` | Exact-AOI building-footprint and tidal-crossing exposure derivative |
| `SCI-002-EXTENSION-VI-REPORT.md` | Gate disposition and restrictions |

## Required restrictions

- Keep Camp Ellis native NAVD88. Do not convert it to Portland MLLW.
- Treat the live `-3.68 ft` sample as one provisional snapshot, not a flood
  observation, forecast or continuous series.
- Treat the 2018 values as official event-level validation anchors only; do not
  infer road closures, flood extents or pavement elevations.
- Preserve the data-release HTTP 403 gate and do not publish restricted raw
  HWM/sensor archives.
- Preserve NOAA H08258/H93 native `Mean Low Water` wording. Do not silently
  relabel it `MLLW` or transform it.
- Do not change production code, thresholds, deployment order or notification
  gates from this research handoff.
