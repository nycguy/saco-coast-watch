# SCI-001 Owner Report

## Result

SCI-001 acquired and qualified two new NOAA NCEI Bathymetric Attributed Grid
(BAG) products intersecting the Saco Pilot 01 computational envelope. This is
an actual data gain over GIS-004, not a duplicate of the prior W00587/W00589
offshore products. The data improve river-mouth and offshore coverage, but do
not establish a complete continuous land-to-seabed surface or a common local
vertical reference.

The dynamic-model gate remains **closed**. No production state was changed.

## Newly acquired data

| Source | Survey | Native product and timing | Native reference | Qualified Pilot 01 coverage |
|---|---|---|---|---:|
| NOAA NCEI | W00449, Saco River | 1 m BAG, 2016-05-19 to 2016-05-26 | NAD83 / UTM 19N; MLLW depth | 65,963 m² in primary AOI, 2.696%; 605,695 m² in domain, 0.533% |
| NOAA NCEI | H12726, Taylor Reef to Woody Island | 4 m combined BAG, 2015-01-06 to 2015-02-05 | NAD83 / UTM 19; MLLW depth | 0 m² in primary AOI; 24,298,656 m² in domain, 21.393% |

The two raw BAG files include elevation/depth and uncertainty bands. W00449
reports approximately 0.250-0.814 m uncertainty within the domain coverage;
H12726 reports approximately 0.234-0.782 m. These are source-specific
uncertainty values, not a combined mosaic error budget. Exact checksums,
dimensions, bounds and pixel counts are in `03-COVERAGE-AUDIT.json`.

The approximate valid-cell union is 24,904,351 m², or 21.927% of the
113,581,003 m² computational domain. The union is labelled approximate because
the source grids have different resolutions and are not being merged into a
model surface.

## Source investigation

### NOAA NCEI

The NCEI survey catalog query for the domain returned 14 catalog records. Two
were actual survey datasets intersecting the domain: W00449 and H12726. The
remaining records were image-service overviews. The NCEI survey reports and
raw BAG files are preserved in the private SCI-001 archive.

W00449 is the most useful new local source. It is a 1 m survey labelled Saco
River, with Portland station 8418150 listed as the survey tide station. It
still covers only a narrow surveyed footprint. H12726 supplies genuine
offshore coverage, but its valid cells do not enter the primary AOI and its
4 m surface cannot substitute for the missing river-mouth/nearshore coverage.

The NOAA BAG image service was also queried and a bounded screening export was
preserved. Its service-level export returned valid-looking values across the
requested image envelope, so it is not treated as a source footprint or
continuous surveyed coverage. The actual BAG NoData masks and catalog records
control qualification.

### USACE

The USACE New England District source inventory identifies a Saco River
condition survey published 2021-08-18. The indexed survey record
`ME_60_SAC_20210721_CS_032` describes July 2021 multibeam soundings, MLLW
vertical datum, Maine West NAD83 horizontal datum, RTK GPS tides and a project
correction of 5.37 ft from the 2003 NOAA 8418606 relationship. It also states
that the federal navigation project was not surveyed in its entirety and that
the map is not a current navigation-depth surface.

The USACE page and eHydro service were not reproducibly downloadable from this
execution environment: the public NAE page returned HTTP 403 in the browser,
and the spatial service timed out/returned 503 during direct retrieval. This
is an access/retrieval blocker, not evidence that the survey is absent. A
narrow draft request for the survey XYZ, metadata and vertical-control record
is preserved in `06-AGENCY-INQUIRY-DRAFT.md`; it was not sent.

### USGS, Maine Geological Survey and NOAA Digital Coast

The existing GIS-004/Phase III evidence remains correctly qualified:

- USGS 3DHP polygons and flowlines are authoritative hydrography, not a
  continuous bathymetric elevation surface.
- Maine Geological Survey nearshore points are actual NAVD88-labelled
  observations, but irregular points do not establish continuous coverage.
- NOAA NGS Coastal Maine 2022-2023 topobathy and USGS/NOAA DEM products are
  already preserved and have water-clarity, multi-mission or coverage gaps.
  They were not reacquired.

## Coverage gate

The primary AOI is 2,446,638.902 m² and the extended computational domain is
113,581,003.393 m², both in EPSG:26919. The new data demonstrate that
continuous surveyed bathymetry exists locally, but they do not fill the
domain. No interpolation, extrapolation, nearest-neighbour fill, land-water
classification or unsupported seam correction was performed.

The release gate remains:

1. **Continuous local bathymetry:** not passed. New coverage is partial.
2. **Common vertical reference:** not passed. Both new BAGs are native MLLW
   depth products; Camp Ellis observations remain native USGS radar gage
   height.
3. **Independent calibration/validation:** not passed. Impact evidence is
   handled by IMPACT-001 and was not duplicated here.

## Camp Ellis vertical-reference resolution

New direct metadata retrieval confirms:

- USGS station `432742070225401`, parameter `00065`, remains published as
  `Gage height, feet [Feet above NAVD88, radar]`.
- The USGS site file reports a site altitude of 0 ft, determined by DEM, with
  4.3 ft accuracy. That site-altitude record is not a sensor-zero survey tie.
- NOAA 8418606 Camp Ellis datums list MLLW 4.06 ft above the station datum and
  identify Portland 8418150 as the control station. The six displayed Camp
  Ellis tidal benchmarks have no published elevation in the current API
  response and are not verified there.
- NOAA VDatum samples remain modelled crosswalk evidence with about 0.117 m
  reported uncertainty. They do not prove that the USGS radar sensor zero is
  tied to the VDatum input frame.

Accordingly, no Camp Ellis-to-NAVD88 or Camp Ellis-to-Portland-MLLW conversion
was created. The W00449/H12726 MLLW depth values remain separate from NAVD88
terrain and USGS native gage height.

## Durable private handoff

The complete new SCI-001 evidence package is preserved privately in the
SacoCast Research Data Drive using ordered chunks no larger than 20 MiB. The
access-controlled manifest records each Drive object, byte count, SHA-256,
the complete archive hash and independent retrieval checks. Public GitHub
contains only permission-cleared reports, checksums, source URLs and
reproduction code. Provider IDs are intentionally omitted here.

## Tests and next action

- `python3 -m unittest discover -s research/coastal-bathymetry-datum-resolution/tests -v`: 3 passed.
- `gdalinfo` succeeded on both new BAG files. Both emit the known non-fatal
  BAG `cornerPoints`/resolution warning.
- SHA-256 and byte-count checks passed before private upload.
- The coverage script reproduced the published audit values.

Next action is to obtain the USACE Saco River survey XYZ/metadata and a direct
Camp Ellis sensor-zero or benchmark tie, subject to owner-approved agency
contact. Even with those items, the missing nearshore/open-bay surface must be
resolved before an actual dynamic model run.
