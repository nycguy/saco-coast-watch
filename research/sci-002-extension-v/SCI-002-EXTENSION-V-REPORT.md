# SCI-002 Extension V: Parallel coastal evidence qualification

Date: 2026-12-13 UTC  
Branch: `research/coastal-science-campaign-2`  
Scope: Saco Pilot 01, Camp Ellis and the registered SCI-002 evidence gates

## Executive result

Extension V produced new, reproducible evidence in all four registered
workstreams. It closes no scientific gate that was explicitly open, but it
materially improves the implementation handoff:

- 76 AOI-clipped road segments across 30 named roads were tested against the
  newly acquired public HAT, HAT+1.6 and HAT+3.9 geometry. The corrected
  centerline intersection totals are 3.174 m, 163.851 m and 2,383.505 m,
  respectively, across 7,231.8 m of road centerline.
- Eagle Avenue has 9.995 m of exact HAT+3.9 centerline intersection out of
  169.867 m, or 5.884%. Island View Avenue has 16.559 m out of 161.633 m, or
  10.245%. These are public modeled geometry comparisons, not observed
  flooding, pavement elevations, closure evidence or risk scores.
- Actual historical GIS dune polygons were recovered from the public UNE/
  ArcGIS January 2024 story. Post-storm and recovered polygons intersect
  Surf Street and Fairhaven Avenue directly. They do not create an inferred
  flood extent and do not directly intersect Eagle or Island View Avenue.
- Fresh bounded operational samples verified NERACOOS wave, meteorological,
  current and Hohonu water-level contracts, plus an NWS hourly forecast
  contract. Missing values and source-specific rights remain explicit.
- NOAA/NCEI H08258 produced 2,295 known historical point soundings from the
  1955 Saco River survey. The survey is MLLW/NAD27-era evidence and is not
  suitable for silent combination with the modern terrain. The USACE 2021
  Saco condition survey independently confirms an MLLW workflow and a
  published 5.37 ft MLLW-to-NAVD88 project correction, but its chart is
  partial and its underlying point file was not identified.

No production application, flood threshold, engineering branch, deployment
artifact or external correspondence was changed.

## Workstream A: AOI-wide modeled roadway exposure

### Method

The analysis used the prior qualified Maine ESCB road centerlines and the
primary AOI in EPSG:26919. Public SMPDC Climate Ready Coast services were
queried for HAT, HAT+1.6 and HAT+3.9 polygons. ArcGIS shell and hole rings
were reconstructed using signed ring orientation, repaired when necessary,
unioned once per scenario and intersected with each AOI-clipped centerline.
Duplicate multipart geometries are therefore not counted repeatedly.

The deterministic processor is
`scripts/derive_exposure_metrics.py`. Its output preserves source segment IDs,
road names, projected lengths, scenario lengths and fractions. A map is
provided at `results/aoi-modeled-road-exposure.png`.

### Results

The immutable Extension V result tree contained a discrepancy in its prior
report narrative. A fresh retrieval of the same four public services and the
restored 76-row road input was processed with the documented projected-union
method. The corrected values above are the promoted values.

The earlier HAT value of 0.0 m is reproducible only when a first-ring-only
shortcut drops the large multipart HAT feature `OBJECTID=2133`. ArcGIS
multipart rings must be assembled as shells and holes; that shortcut is not a
valid polygon reconstruction. The earlier HAT+1.6 value of 141.6 m cannot be
reproduced from the current authoritative response, the restored road rows or
the documented method. It remains an unresolved historical intermediate and
is not promoted. HAT+3.9 independently reproduces 2,383.505 m. The full
row-level reconciliation is recorded in
`results/aoi-wide-exposure-comparison.json`.

| Road | AOI centerline | HAT | HAT+1.6 | HAT+3.9 |
| --- | ---: | ---: | ---: | ---: |
| Eagle Avenue | 169.867 m | 0.000 m | 0.000 m | 9.995 m / 5.884% |
| Island View Avenue | 161.633 m | 0.000 m | 0.000 m | 16.559 m / 10.245% |
| Seaside Avenue | 848.547 m | 0.000 m | 22.866 m / 2.695% | 451.793 m / 53.243% |
| Camp Ellis Avenue | 317.245 m | 0.000 m | 18.928 m / 5.966% | 317.245 m / 100.000% |
| Surf Street | 855.009 m | 0.000 m | 0.000 m | 0.000 m |
| North Avenue | 275.147 m | 0.000 m | 0.000 m | 232.880 m / 84.638% |
| Bay Avenue | 163.237 m | 0.000 m | 19.209 m / 11.768% | 156.972 m / 96.162% |
| West Avenue | 315.400 m | 0.944 m / 0.299% | 5.989 m / 1.899% | 253.725 m / 80.446% |

The full 30-road and 76-segment result is machine-readable in
`results/aoi-wide-exposure-comparison.json`. The public road vulnerability
service also returned 379 AOI records. Its records are retained as source
context only; no `VA_Score` was converted into an operational risk or closure
claim.

The public HAT+3.9 scenario is not the City CAAP 1% annual chance storm-surge
plus 3.0 ft scenario. HAT+1.6 is not a surveyed road height. In particular,
the results do not replace the pavement-specific Extension IV conclusion for
the existing 8.79 ft Eagle and 9.51 ft Island View research candidates.

## Workstream B: historical impact and infrastructure evidence

The UNE/ArcGIS story chain was followed to its public web map and three actual
FeatureServer layers:

- PreStorm_Dunes2, one feature labelled Hills Beach and dated 2021;
- Post_Storm_Dunes, 327 features dated February through April 2024;
- Recovered_Dunes, 356 features dated September 2024.

The layer geometry was parsed in EPSG:26919 using ArcGIS shell/hole semantics.
Within the primary AOI, the union areas are 14,172.429 m² for the pre layer,
7,374.897 m² for the post layer and 8,193.285 m² for the recovered layer.
The pre layer has no feature labelled Camp Ellis, so it is not valid to report
a pre-storm Camp Ellis area from that layer. The post layer has 32 named Camp
Ellis features and the recovered layer has 15.

Direct road joins are limited to what the polygon geometry proves:

| Layer | Surf Street | Fairhaven Avenue |
| --- | ---: | ---: |
| Post-storm | 102.999 m across 3 segments | 9.347 m |
| Recovered | 172.043 m across 3 segments | 1.415 m |

No direct dune-polygon intersection was found for Eagle Avenue or Island View
Avenue. The result is a real historical coastal-change evidence layer, not an
inferred flood footprint.

Independent narrative evidence was integrated with explicit precision limits:
the City of Saco reported localized flooding and temporary traffic limits in
Camp Ellis on January 10, 2024, and corridor restrictions affecting Seaside
Avenue, Ferry Road, Bayview Road and Camp Ellis side streets on January 13.
The City/USACE January 30 Project Partnership Agreement and York County's
public restoration record confirm the storm-damage and infrastructure context.
The municipal social records were available through a public mirror, so their
original City detail-page URLs remain an owner follow-up rather than being
represented as recovered direct links.

## Workstream C: operational monitoring and forecasts

The bounded live capture covered roughly 25 hours from December 12 to 13,
2026 UTC:

| Source | Sample | Result |
| --- | ---: | --- |
| NERACOOS B01 waves | 27 rows | complete selected columns; Hs 0.7395 m, period 9.091 s in latest row |
| NERACOOS B01 meteorology | 152 rows | complete selected columns in bounded sample |
| NERACOOS B01 surface currents | 27 rows | one missing current-speed value, preserved as missing |
| NERACOOS Hohonu Scarborough | 2,872 rows | NAVD88 meters/feet complete; forecast column missing in all rows |
| NWS Camp Ellis point/hourly | 156 periods | valid GYX 70,48 contract and seven-day hourly response |
| NDBC 44007 | realtime text | valid offshore contract; several wave fields were `MM` |
| USGS Camp Ellis gage | unavailable | HTTP 503 during this bounded retrieval |

The NERACOOS and NWS observations/forecast contracts are suitable for a
research adapter and freshness/QC tests. They are not yet evidence of
long-term uptime, model skill or local breaking-wave conditions. UNE-derived
rights remain source-specific and permission-gated. The USGS native NAVD88
gage remains deliberately separate from the Portland MLLW flood thresholds.

The retrieval pattern and explicit missing-value logic are in
`scripts/qualify_operational_sources.py`. The compact handoff is
`results/operational-source-qualification.json`.

## Workstream D: targeted bathymetry, vertical datum and permissions

### NOAA/NCEI H08258

The official NCEI H08258 record covers Jordan Point to Factory Island in the
Saco River, with survey dates October 12 through November 11, 1955. The A93
file contains 2,308 records, of which 2,295 are known sounding records. The
decoded bounding box is 43.459957 to 43.495631 N and 70.449156 to 70.372252 W.
Values range from -1.8 m to 12.2 m with a median of 1.8 m. The H93 metadata
identifies Mean Low Water and original NAD27, and says the sounding values were
originally feet even though A93 code 711 is delivered with tenths implied in
meters. The parser preserves the published value semantics and does not apply
an invented NAVD88 conversion.

The raw A93 file is not placed in the public repository because NCEI states
that no license has been assigned. Its URL, byte count and SHA-256 are in the
source manifest; the raw file remains a private research input pending rights
resolution. `scripts/parse_hyd93_a93.py` provides reproducible parsing.

### USACE 2021 survey

The official `ME_60_SAC_20210721_CS_032` condition-survey chart describes:

- Maine West, ME-1802 NAD83 horizontal reference;
- MLLW vertical reference and U.S. survey feet;
- RTK GPS tides using a Trimble SPS 855 and R2 Sonic 2024 multibeam;
- a 5.37 ft MLLW-to-NAVD88 correction cited to NOAA 8418606 as of April 21,
  2003;
- shoalest soundings from July 2021; and
- a project that was not surveyed in its entirety.

This is independent and valuable datum evidence, but it is not a complete
nearshore terrain surface and does not by itself establish the Camp Ellis
radar sensor zero. The underlying point file/XYZ and a complete coverage
footprint were not identified in the bounded acquisition.

### Gates that remain open

The following remain owner or external-source dependencies:

1. A defensible Camp Ellis sensor-zero and benchmark tie to the selected
   operational vertical reference.
2. Continuous modern nearshore/offshore bathymetry with rights and a common
   datum.
3. Survey-quality independent high-water-mark or closure geometry.
4. Redistribution permissions for NOAA H08258 raw points and any UNE-derived
   monitoring data.
5. A USACE point-file handoff if it is available for research reuse.

No external requests were sent. The exact unsent requests are recorded in
`results/targeted-science-qualification.json`.

## ENG-009 implementation-ready handoff

ENG-009 can consume these artifacts as research-only inputs:

- `results/aoi-wide-exposure-comparison.json` for scenario-specific road
  segment metrics, with `HAT`, `HAT_plus_1_6` and `HAT_plus_3_9` kept as
  distinct provenance values;
- `results/historical-impact-evidence.json` for direct polygon joins and
  separately typed municipal narrative records;
- `results/operational-source-qualification.json` for adapter contracts,
  units, missing-value behavior and rights gates;
- `results/targeted-science-qualification.json` for datum and permission
  states; and
- `results/aoi-modeled-road-exposure.png` for the contextual map.

The consumer must preserve `unknown` separately from zero, must not turn a
modeled intersection into an observed flood claim, must not expose restricted
raw data, and must not alter flood thresholds or the registered deployment
order. The existing Extension IV pavement candidates and their labels remain
unchanged.

## Verification

The focused test suite covers ArcGIS shell/hole topology, missing operational
values and A93 known-sounding filtering. The full local validator remains the
repository-level check. The browser stage may remain environment-limited if
the pinned Chromium executable is unavailable; this research-only checkpoint
does not authorize a production deployment.
