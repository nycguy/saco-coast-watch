# Integrated Coastal Science Campaign Report

Date: 2026-12-12 UTC  
Campaign: IMPACT-002, WAVE-001 and EXPOSURE-001  
Primary reporting branch: `research/coastal-independent-flood-validation`

## Executive summary

The coordinated campaign produced three independently reproducible research
checkpoints without modifying `main`, production infrastructure or the live
application. The work acquired actual public source bytes, qualified measured
station observations and wave records, executed analytical wave benchmarks,
and built a bounded public-infrastructure inventory for the Saco Bay study
envelope.

The strongest new validation evidence is a datum-qualified pair of Camp Ellis
and Portland total-water-level peaks for the January 4 and March 2, 2018
nor'easters. The evidence supports station-event benchmarking, not local flood
depth, inundation extent, runup or splashover validation. Actual USGS high-water
mark files were not added because the available ScienceBase/STN endpoints
returned HTTP 403 during this execution.

WAVE-001 established a tested analytical benchmark for linear dispersion,
shoaling/refraction bookkeeping and Stockdon-style synthetic runup. It also
qualified actual B01, UNE Spotter and NDBC wave observations. The historical
NWS/NOAA nomogram publication was recovered, but its exact operational
coefficients and calibration rows were not recoverable from the available
public artifact, so no undocumented coefficient was reproduced.

EXPOSURE-001 produced 189 MaineDOT public asset records and 4,343 public-road
context records in EPSG:4326. The asset inventory contains 73 bridges, 22 large
culverts and 94 cross-culverts. It also qualified 328 exact source-link
relationships. These are inventory relationships, not observed impacts,
condition assessments or current flood-risk conclusions.

## New scientific findings

### Historical water levels

The USGS SIR 2020-5048 station table reports the following total-water-level
peaks in feet above NAVD88:

| Event | Portland 8418150 | Camp Ellis 432742070225401 |
|---|---:|---:|
| 2018-01-04 | 8.42 ft at 12:30Z | 8.10 ft at 12:36Z |
| 2018-03-02 | 7.91 ft at 11:12Z | 7.81 ft at 11:30Z |

The report identifies the Camp Ellis gage datum as NAVD88 with a 0.00-ft
conversion for these published observations. The NOAA Camp Ellis benchmark
sheet remains important control evidence, but it does not establish a current,
survey-backed conversion from this USGS NAVD88 series to the NOAA station's
MLLW datum. No unsupported conversion was applied.

### Nearshore wave science

The acquired records provide actual, differently situated wave observations:

| Source | Product | Qualified rows | Period represented |
|---|---|---:|---|
| NERACOOS ERDDAP | Western Maine Shelf B01 waves | 1,000 | 2026-11-01 to 2026-12-12 |
| NERACOOS ERDDAP | Western Maine Shelf B01 meteorology | 5,990 | acquired source interval |
| UNE ERDDAP | Spotter 32787C | 1,891 valid significant-wave-height rows | acquired source interval |
| UNE ERDDAP | Spotter 32905C | 1,862 valid significant-wave-height rows | acquired source interval |
| NDBC | Buoy 44007 standard file | 3,088 valid WVHT rows | acquired source interval |

The executable benchmark passed a linear-dispersion residual of approximately
`-1.11e-16`, preserved positive wave energy under the tested shoaling step,
produced a finite refracted direction, and returned a synthetic Stockdon
runup of `1.6326267737 m`. These results qualify implementation behavior and
physical bookkeeping under the stated assumptions. They are not a local Saco
forecast or a site-calibrated runup result.

### Public infrastructure

The compact MaineDOT inventory is bounded to the campaign extraction envelope
`[-70.50, 43.40, -70.25, 43.60]`, EPSG:4326. All retained geometries passed
coordinate and duplicate checks. Stable IDs are namespaced by source and source
record. MaineDOT `OBJECTID` is used for unique road snapshot records because
the source `link_id` is not unique; `link_id` is retained only for qualified
relationship joins.

The USACE public Saco River page provides narrative context for three small
stone jetties and a 6,600-foot entrance breakwater. A permission-cleared,
machine-readable geometry and crest-elevation dataset was not acquired, so no
protective feature geometry was fabricated.

## Integrated scientific data architecture

The machine-readable contract in
`docs/parallel-campaigns/INTEGRATED-COASTAL-DATA-CONTRACT.json` defines the
shared keys and rejection rules. The integration model connects:

1. `event_id` to storm windows and independent validation partitions.
2. `station_id` to observed water levels and wave records, preserving source
   coordinates, units, timestamps and vertical datum.
3. `asset_id` and `road_record_id` to public infrastructure geometry and
   source provenance.
4. `observation_id` to measured evidence, uncertainty and validation eligibility.
5. Terrain and bathymetry references to spatial context only until the SCI-001
   continuous coverage and vertical-reference gates are passed.

The campaign demonstrates actual evidence relationships between the 2018 event
IDs and water-level stations, actual wave observations and source metadata,
and public asset records and their source road links. It does not demonstrate
an observed wave-to-flood or asset-impact relationship. Those remain research
hypotheses until local geometry, continuous bathymetry, vertical continuity,
and independent spatial observations are available.

## Validation and modeling readiness

January 2018 is registered as a calibration candidate and March 2018 as a
held-out validation candidate. The protocol was executed against synthetic
model outputs only. No calibrated dynamic model, hindcast skill score, flood
depth validation, runup validation or splashover prediction claim is made.

The following gates remain open:

- Actual USGS STN/HWM files must be retrieved and spatially screened for Saco
  Bay applicability.
- Camp Ellis NAVD88 and NOAA MLLW continuity must be established with current
  survey-backed control before datum conversion.
- Continuous nearshore and offshore bathymetry and its vertical reference must
  pass SCI-001 qualification.
- Structure and beach geometry, crest elevations and roughness information are
  incomplete for any local overtopping or splashover model.
- UNE-derived data redistribution and automated-acquisition permissions remain
  governed by UNE-001.

Accordingly, future Saco dynamic modeling should begin with a controlled,
offline benchmark architecture and synthetic or fully permission-cleared
inputs. It should not run an unqualified actual-site coastal hindcast yet.

## Recommendations for future application integration

ENG-006 may consume the published contracts to expose provenance-aware layers
for the Coastal Atlas, Evidence Ledger and Signal Board. Recommended display
semantics are:

- label station peaks as total-water-level observations, not flood depths;
- show wave records with source, station position, valid interval and QC state;
- show public infrastructure as inventory records with source-date and
  coverage warnings;
- visually distinguish measured evidence, model guidance, hypotheses and
  missing coverage;
- block datum-incompatible comparisons and expose null uncertainty rather than
  displaying false precision.

No application integration was performed in this campaign.

## Durable handoff

The raw acquisition handoff is preserved privately as
`IMPACT-002-WAVE-001-EXPOSURE-RAW-20261212.tar.gz`. It is 9,362,870 bytes,
below the 20 MiB handoff limit, with SHA-256
`ff0e27b235714a0096acf25dbc5a40e47c45ddd811a3b3f7937555073d86aa5b`. The
private sidecar checksum was uploaded with the archive. Private file IDs and
links are intentionally excluded from public GitHub artifacts.

## Resume instructions

1. Recover the USGS data-release child files through an approved route and run
   the IMPACT-002 validator against actual HWM and sensor records.
2. Complete the SCI-001 datum and continuous-bathymetry gates before any local
   dynamic wave or flood model run.
3. Add permission-cleared beach, structure and protective-feature geometry to
   the EXPOSURE-001 asset schema.
4. Extend the WAVE-001 benchmark with a documented SWAN/XBeach/SFINCS test
   case only after boundary, bathymetry and vertical-reference inputs qualify.
5. Preserve January 2018 as calibration candidate data and March 2018 as
   held-out validation data; do not tune on both.

## Checkpoints

- IMPACT-002: `research/coastal-independent-flood-validation`
- WAVE-001: `research/coastal-wave-splashover-science`
- EXPOSURE-001: `research/coastal-infrastructure-exposure`

The coordination register records the verified branch heads and remaining
blockers. No branch was merged into `main`, and no production deployment was
performed.
