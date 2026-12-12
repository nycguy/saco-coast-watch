# SCI-002 AOI Lineage and ENG-009 Handoff

## Result

The AOI lineage is reconciled. The apparent area conflict is a versioned geometry change, not a measurement discrepancy.

The Phase II land-oriented polygon and the Phase III land-exposure polygon are byte-different files but geometrically identical in EPSG:26919:

- 73 vertices in each geometry
- maximum coordinate difference: 0 m
- area: 629,684.9141 m², or 0.6296849141 km²

Phase III then added a provisional water geometry. Its primary land-water AOI is 2.4466389018 km², including 1.8169539877 km² of derived water area. The Phase II 98.1834140102 km² computational domain and the Phase III 113.5810033930 km² computational domain are distinct 5,000 m buffered domains.

The machine-readable lineage and all 27 GIS-005 artifact dispositions are in [SCI-002-AOI-LINEAGE-ENG-009.json](sci002_mgs/SCI-002-AOI-LINEAGE-ENG-009.json).

## AOI variants

| Variant | Area | Status |
|---|---:|---|
| Phase II primary / Phase III land exposure | 0.629685 km² | Exact retained land geometry |
| Phase III primary land-water | 2.446639 km² | Provisional research water extension |
| Phase II computational domain | 98.183414 km² | Superseded buffered research domain |
| Phase III computational domain | 113.581003 km² | Current expanded research domain |

All geometry is EPSG:26919. None is a legal shoreline, surveyed hydraulic boundary, or production flood mask.

## Compact GIS-005 consumer disposition

The GIS-005 manifest contains 27 entries. The candidate branch has 20 entries present, of which 19 match the manifest hash. One present CSV is stale and must not be treated as current:

`products/elevation/road-elevation-profiles.csv`

The seven manifest artifacts absent from the candidate branch are explicitly recorded as omissions:

- NOAA ENC depth areas
- NOAA ENC depth contours
- NOAA ENC soundings
- dynamic-model gate provenance
- Maine E911 Pilot 01 roads
- independent connectivity review
- USGS 3DHP waterbody polygons

The omitted artifacts are not reconstructed from similarly named files. The source package remains private and authoritative.

## ENG-009 consumption sequence

1. Retrieve the existing 21 private archive chunks using the Drive manifest.
2. Reassemble and verify the 422,154,939-byte archive, SHA-256 `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`.
3. Materialize the exact source AOI and rerun the archived AOI tests.
4. Use the 27-entry manifest to verify candidate artifacts before consumption.
5. Treat the stale CSV and seven omissions as blocked inputs.
6. Preserve the distinction between land exposure, provisional land-water AOI, and computational domain.
7. Do not infer continuous bathymetry, a common vertical datum, dynamic readiness, or production eligibility from static artifact presence.

No engineering branch was edited by this handoff. No production or main-branch state changed.
