# ENG-009 GIS-005 consumer qualification

SCI-002 checkpoint `71180294d32fba2334d637ac956296ea2e8b0f03` clears the
narrow upstream transport/materialization blocker. ENG-009 consumes metadata,
resident compact derivatives and a non-observational review fixture only. The
private 422,154,939-byte archive and source identifiers are not copied.

## Reconciled lineage

| Version | Area | Meaning | Disposition |
| --- | ---: | --- | --- |
| Archived land exposure | 629,684.914 m² | Land geometry reproduced by SCI-002 | Verified upstream |
| Resident primary land-water | 2,446,638.902 m² | Bounded research geometry | Included as labeled derivative |
| Computational domain | 113,581,003.393 m² | Analysis envelope | Included as labeled derivative |

The first two values are different products. They are not interchangeable, and
MGS feature counts are not reclassified between them. The resident GIS-005
manifest declares 27 artifacts; seven declared artifacts are absent from this
consumer branch and the resident road-profile CSV has a stale checksum. Those
are preserved as open evidence rather than reconstructed from inference. The
matching resident road-profile JSON remains available.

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
