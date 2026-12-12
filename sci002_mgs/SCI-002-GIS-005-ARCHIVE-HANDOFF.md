# SCI-002 GIS-005 exact archive recovery checkpoint

Date: 2026-12-12 UTC  
Assignment: `SCI-002`  
Upstream: `GIS-005` / `INFRA-004`

## Verified result

The exact private INFRA-004 terrain archive was recovered through the
authorized SacoCast Research Data Drive connector. The prior execution record
was transport-blocked, not source-missing.

- Archive: `research-handoff-coastal-terrain-representative-data.zip`
- Reassembled bytes: `422154939`
- Reassembled SHA-256:
  `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`
- Ordered chunks: `21`
- Chunk bound: `20,971,520` bytes maximum
- Per-chunk size and SHA-256 checks: `21/21 passed`
- Independent Drive retrieval and local reassembly: passed
- Private manifest with provider IDs: retained in Drive only; no signed URL or
  provider ID is published here.

## Exact AOI source materialization

The recovered archive contains:

`research/coastal-terrain-and-flood-modeling/original/aoi-coastline.geojson`

Materialized source bytes: `6,213,550`  
Source SHA-256:
`588d12234147a679ef75bc4889a14a90cb8f4e7b031684c3dc19e9b401ca8ac0`

The source is a `MultiLineString` FeatureCollection with one feature. The
archived `scripts/build_saco_pilot_aoi.py` identifies the actual Atlantic and
Saco River shoreline components by documented bounds and component lengths.
The generation inputs also include the archived Maine E911 boundary-road
GeoJSON and the source-specific processing scripts.

## Reproduction and tests

After materializing the archive into a private workspace, the archived
`tests/test_pilot01.py` suite was rerun with the recovered source and its
dependencies:

```text
python3 -m unittest tests/test_pilot01.py -v
4 passed
```

The archived AOI generator was then executed. Its regenerated primary AOI had
the same area, `629684.9141028867 m²`, and the same bounds as the archived
derivative. Shapely `equals_exact(..., 0.001)` returned true. This closes the
specific missing-source materialization error reported by ENG-007.

The recovered archive inventory also confirms the original terrain DEMs,
NOAA/USACE bathymetry, MGS sample extracts, source metadata, scripts, tests and
processed research products are present. This does not change the scientific
gates: continuous local bathymetry, a common vertical reference, dynamic model
qualification and independent validation remain open.

## ENG-008 handoff

ENG-008 may now consume the exact GIS-005 archive-recovery evidence and use the
recovered AOI source in a private research workspace. Candidate engineering
must not copy the private archive, Drive IDs, signed URLs or restricted raw
bytes into the public application. The GitHub checkpoint proves source
materialization and upstream test reproduction only; it does not authorize
production integration or promote static research products to operational
status.
