# SCI-002 MGS Nearshore Survey System qualification checkpoint

Date: 2026-12-12 UTC  
Assignment: `SCI-002`  
Source: Maine Geological Survey Nearshore Survey System public FeatureServer

## Result

The previously count-only MGS checkpoint was extended to a complete, reproducible
record acquisition for the two requested beach groups and an exact-domain
geographic supplement.

- Camp Ellis: 59,319 records, complete `Beach_Name='Camp Ellis'` object-ID set.
- Saco: 320,186 records, complete `Beach_Name='Saco'` object-ID set.
- Other records: 37,670 records intersecting the GIS-005 computational-domain
  envelope, restricted by `Beach_Name NOT IN ('Camp Ellis','Saco')`.
- Total raw features retrieved: 417,175.
- Unique `OBJECTID` values: 417,175. Duplicate object IDs: 0.
- Missing geometry, elevation and timestamp values: 0 in the retrieved set.
- Geometry versus Easting/Northing mismatch over 0.01 m: 0.
- Raw response pages: 210, each retained as a response body with SHA-256.

The exact GIS-005 primary AOI and computational-domain GeoJSON derivatives were
retrieved separately and hashed. Local point-in-polygon tests classified
202,688 records inside the primary AOI and 412,677 inside the computational
domain. This classification is spatial evidence only. The AOI is research
geometry, not a legal shoreline or a surveyed model boundary.

## Source and references

- Feature layer: `https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_NSS_Bathymetric_Elevation/FeatureServer/0`
- Query endpoint: same path with `/query`
- Layer CRS: EPSG:26919.
- Elevation field: `Elev_m_NAVD`, metres.
- MGS FAQ: the source describes processed soundings as NAVD88 in a Geoid18B
  processing context and describes 10 m natural-neighbour rasters only where
  point density supports a raster.

The acquisition used an explicit `OBJECTID ASC` order, independent ID-set
queries, 2,000-record offset pages, retries with exponential backoff, and a
per-page omission check. The raw archive contains layer metadata, AOI inputs,
ID responses, all point response pages, normalized JSONL, coverage summary,
change-screen output, and the standalone point-cloud exhibit.

## Coverage and scientific interpretation

Camp Ellis records span 2016-09-02 through 2025-10-11 and have source elevations
from -12.076 to 1.207 m in the recorded NAVD context. Saco records span
2018-08-27 through 2022-08-19 and have source elevations from -7.684 to 3.441
m. The exact service values and timestamps are preserved; no interpolation was
performed.

The reproducible 3D exhibit is a deterministic, sampled point cloud. It uses
the measured `Elev_m_NAVD` values, keeps the source vertical context, supports
beach and survey-year filters, and leaves unsurveyed gaps empty. It is not a
continuous terrain, bathymetric, inundation or forecast surface.

## Historical seabed-change screen

A bounded descriptive screen grouped Camp Ellis and Saco records into 10 m
EPSG:26919 cells and compared same-cell medians for years with at least three
records. It produced 21,034 candidate multi-year cells, with raw deltas from
-1.970 to 2.709 m and a median raw delta of 0.018 m.

These are not qualified seabed-change measurements. The source-level
survey-specific error budget, stable-footprint requirements and datum/processing
consistency needed for a change claim are not established here. The output is
therefore a candidate-screen for later survey qualification, not a result to be
used for calibration, forecasting or production display.

## Rights and release boundary

The service is publicly queryable, but public queryability does not by itself
resolve redistribution or derived-product terms. The full raw archive is held
in the private SacoCast Research Data Drive. The GitHub handoff contains only
permission-cleared acquisition code, compact qualification evidence and hashes.

Maturity: `structurally_validated_public_source`.  
Release eligibility: private research and ENG-008 source-contract review only.  
Not qualified: continuous seabed surface, direct Camp Ellis gauge sensor-zero
tie, operational wave/runup/overtopping product, calibrated dynamic flood model,
or public production data layer.

## Reproduction

```text
python3 sci002_mgs/acquire_mgs_nss.py --output sci002_mgs/mgs-nss-acquisition
python3 -m unittest discover -s sci002_mgs/tests
```

The acquisition is intentionally network-backed and records source snapshots;
the service can change after this checkpoint. Reproduction must compare the
new metadata, object-ID sets, page hashes and source timestamps rather than
assuming byte identity with this snapshot.
