# SCI-002 S5/S7 Bathymetry, Datum and Spatial Validation Gate Report

This is a local, sanitized research artifact. It contains compact statistics,
source qualification and validation leads only. No GitHub files, production
code, external correspondence, raw restricted records, Drive identifiers or
signed download URLs are included.

## Computed coverage

The analysis explicitly reprojected WGS84 NOAA vectors horizontally into
EPSG:26919 for area calculations. No vertical transformation was performed.

| Source | Records | Primary AOI coverage | Computational-domain coverage | Qualified interpretation |
|---|---:|---:|---:|---|
| NOAA ENC depth areas | 287 polygons | 73.4874% | 49.1276% | Charted bathymetry footprint; native chart datum |
| USGS 3DHP waterbody | 155 polygons | 72.0431% | 49.6680% | Current water geometry; not a terrain or bathymetry surface |
| NOAA ENC depth contours | 311 lines | line product | line product | Native charted contour context |
| NOAA ENC soundings | 1,498 points | point product | point product | Native charted sounding context |
| USGS 3DHP flowlines | 425 lines | line product | line product | Connectivity context only |

Native ENC attribute ranges were retained as chart values: depth-area
`DRVAL1` from -2.8 to 36.5, `DRVAL2` from 0.0 to 54.8, contour `VALDCO`
from 0.0 to 36.5, and sounding `Z` from 0.1 to 46.0. These values are not
treated as NAVD88 elevations.

## Vertical datum gate

The recovered terrain/topobathy metadata is in NAVD88 / Geoid18 context. The
USGS Camp Ellis gage is reported as feet above NAVD88, radar. The NOAA VDatum
samples are modeled NAVD88-to-MLLW zero-to-zero evidence with 0.117 m reported
uncertainty. They do not establish the Camp Ellis radar sensor zero and are not
used to convert observations, chart depths or thresholds.

The common-vertical-reference gate therefore remains **closed**.

## Independent validation candidates

Six official or research leads were identified in the recovered impact
evidence. The strongest are the UNE Camp Ellis dune survey dataset, the Old
Orchard Beach New Salt Road engineering record, and the City of Saco shoreline
survey summary. The recovered records contain no qualified geometry for these
leads, so they remain acquisition/permission/CRS-control tasks rather than
calibration targets. Copyrighted news records remain link-only and were
excluded from the qualified spatial set.

## Gate disposition

- Authoritative water geometry: passed as contextual hydrography.
- Charted bathymetry footprint: passed as an inventory/coverage product.
- Continuous local bathymetry: not passed.
- Common vertical reference: not passed.
- Independent spatial flood/HWM validation: not passed; leads identified.
- Dynamic model release: not passed and not attempted.

The machine-readable details and source-rights matrix are in
`sci-002-gates-qualification.json`.
