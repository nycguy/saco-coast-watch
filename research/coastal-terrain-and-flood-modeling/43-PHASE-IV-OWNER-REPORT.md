# GIS-004: Saco Pilot 01 Phase IV Owner Report

## Result

GIS-004 completed the registered Phase IV acquisition and qualification work on the research branch. Authoritative water geometry, chart-derived bathymetry vectors, vertical-reference evidence, and current forcing metadata were acquired and preserved. The evidence improves the scientific foundation, but the release gate for an actual dynamic hydrodynamic model remains closed.

No production files, `main`, deployment workflows, Workers, D1, scheduled jobs, subscriber data, notifications, or production data sources were changed.

## Actual acquisition

| Evidence | Result | Scientific qualification |
| --- | --- | --- |
| USGS 3D Hydrography Program `3DHP_all` Waterbody | 155 polygons | Current authoritative polygon geometry; not treated as complete ocean coverage or surveyed banklines |
| USGS 3DHP `Flowline` | 425 features; 121.657 km clipped union length | Current channel geometry; not treated as surveyed riverbanks |
| NOAA ENC Direct to GIS depth areas | 287 polygons; 55,799,614.536 m² clipped footprint | Actual charted depth-area geometry; native chart datum, not a continuous elevation raster |
| NOAA ENC Direct to GIS depth contours | 311 features | Chart-derived contour evidence; not interpolated into a bathymetric surface |
| NOAA ENC Direct to GIS soundings | 1,498 points | Actual sounding evidence; points are not promoted to continuous coverage |
| NOAA ENC shoreline-construction area | 4 features | Chart-derived structure geometry; not treated as surveyed jetty crest or legal boundary |
| NOAA CO-OPS | Station 8418606 Camp Ellis and 8418150 Portland metadata, datums, and benchmarks | Reference metadata archived; no unsupported datum conversion performed |
| USGS NWIS Camp Ellis | Site 432742070225401, parameter 00065 | Native published context retained as “Feet above NAVD88, radar” |
| NOAA VDatum | Six valid samples; modeled MLLW zero in NAVD88 1.515–1.522 m; reported uncertainty 0.117 m | Modelled crosswalk evidence only; does not establish the Camp Ellis radar sensor-zero tie |
| NWS Gray/Portland RR9 | Current product retrieved, issued 2026-12-12T12:12:00Z | Available forcing evidence; not used to run or calibrate a model |

The NOAA ENC Harbour shoreline-construction-line query returned an explicit ArcGIS query error. That failure is retained in `metadata/phase4-source-retrieval.json`; it was not silently treated as an empty successful result. Approach-scale layers returned successful zero-feature responses for this bounded extent.

## Coverage qualification

The acquired waterbody polygons cover 72.0431% of the primary analytical area and 49.6680% of the full 113.581003 km² computational domain. The NOAA ENC depth-area footprint covers 73.4874% of the primary area and 49.1276% of the full domain. These are source-footprint measurements only. They do not establish continuous local bathymetry because chart depth polygons, contours, and points have gaps and retain their native chart datum.

The existing Phase III 1 m native terrain collar remains the only continuous local surface currently available in the checkout. Its prior qualified coverage is 6.461% of the computational domain. Existing NOAA NGS topobathy metadata and four local tiles were not reacquired or modified.

## Dynamic-model gate

The deterministic synthetic benchmark passed all three cases, including barrier/saddle behavior and monotonic stage response. This remains a numerical regression benchmark, not a Saco Bay simulation or forecast.

The actual-data dynamic model was not run because the registered science gate remains unmet:

1. continuous local bathymetry/elevation coverage is incomplete;
2. the Camp Ellis native NAVD88 radar reference has no direct sensor-zero benchmark tie in the acquired evidence; and
3. independent historical observations for dynamic calibration and validation remain unqualified.

The geographic prescribed-stage smoke test could not be rerun in this checkout because the existing large terrain TIFF is intentionally materialized outside the public branch. Its prior derived result remains clearly labeled hypothetical and is not promoted to a Phase IV dynamic result.

## Durable private handoff

The complete Phase IV source vectors, vertical metadata, forcing evidence, coverage products, audits, and dynamic gate were packaged as:

- archive: `research-handoff-saco-gis-004-phase-iv-data.zip`
- archive bytes: `3,949,376`
- archive SHA-256: `43acc9006efcdbd61afb29489685c6e181b6dd4c964d7b81c38eecbb5e4c2ec6`
- chunks: 1
- chunk limit: 20,971,520 bytes
- private Drive manifest: `GIS-004-20MiB-MANIFEST.json` (`1h6tfy-1C0M1Nm72kMsQEncZab9ODzzDP`)

The uploaded chunk was independently retrieved, matched byte count and SHA-256, reassembled, and passed `unzip -t`. Existing INFRA-003 and INFRA-004 archives and chunks were preserved unchanged.

## Tests and checkpoint

- GIS-004 regression tests: 5 passed.
- Synthetic numerical benchmark: 3/3 cases passed.
- Existing research suite: 14 tests passed; 1 existing AOI test is blocked by the intentionally non-materialized `original/aoi-coastline.geojson` source artifact.
- Geographic prescribed-stage smoke: blocked by the intentionally non-materialized Phase III terrain TIFF; no false pass claimed.
- Public branch changes are research-only and contain no raw Phase IV source vectors or private archive contents.

The companion `44-PHASE-IV-RESUME.md` records the exact next prerequisites. The master coordination register is updated only after this branch checkpoint is pushed and remotely verified.
