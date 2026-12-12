# ENG-009 GIS-005 consumer qualification

SCI-002 checkpoint `71180294d32fba2334d637ac956296ea2e8b0f03` and Extension II
`c15348a97ae20ce9b26c8fe467e16b3ea2401650` are consumed without repeating
scientific acquisition. ENG-009 verifies the permission-cleared GIS-005 package
at `b86a0fd89142a7ca03838d08fc97792d49741586`: 27/27 artifacts, 25,445,058
bytes, all manifest hashes matched, and the authoritative road CSV replaced the
stale consumer copy. The private 422,154,939-byte archive and source identifiers
are not copied.

## Reconciled lineage

| Version | Area | Meaning | Disposition |
| --- | ---: | --- | --- |
| Archived land exposure | 629,684.914 m² | Land geometry reproduced by SCI-002 | Verified upstream |
| Resident primary land-water | 2,446,638.902 m² | Bounded research geometry | Included as labeled derivative |
| Computational domain | 113,581,003.393 m² | Phase III analysis envelope | Included as labeled derivative |

The first two values are different products. They are not interchangeable, and
MGS feature counts are not reclassified between them. Extension II also records
the distinct Phase II computational domain of 98.1834140102 km². The exact
27-entry GIS-005 manifest is now materialized and independently verified in
`research/gis-005`; no omitted artifact was reconstructed from inference.
The browser candidate still renders only an explicit non-observational fixture,
so compact GIS derivatives are not silently promoted to bathymetry, flood,
road-impact, or forecast evidence.

## Source and rights gate

- MGS NSS is EPSG:26919 with native `Elev_m_NAVD` and NAVD88/Geoid18B source
  context. No MLLW or Camp Ellis sensor-zero conversion is applied.
- MGS structural QC reported 417,175 unique features, 202,688 in the primary
  AOI and 412,677 in the computational domain.
- The research route renders an explicit deterministic fixture, not measured
  records. Empty areas remain unsurveyed; no interpolation, continuous
  seabed, flood, road, property or forecast claim is made.
- The exact source/AOI hashes and upstream checkpoint are recorded in
  `data/research/gis-005/aoi-lineage.json` and
  `data/research/sci-002/sci-002-integration.json`.
- The upstream GIS product suite passed 3 tests after exact materialization;
  0 qualified seabed-change cells remain, and the private terrain archive was
  not retrieved into this engineering branch.
