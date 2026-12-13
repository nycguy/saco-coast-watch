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

## Roadway QC consumer

The exact SCI-002/GIS-005 roadway handoff at
`3b171b69d7a2b136b3c35e31d8403ce78c054f6d` is consumed through the compact,
permission-cleared contract at `data/research/gis-005/road-elevation-qc.json`.
The consumer preserves all 145 terrain values and records 145/145 exact
composite matches, zero missing samples and NOAA source code 2 for all
candidates. Source identity, the 2022–2023 period, EPSG:26919 consumer
coordinates, native source raster CRS, metres, NAVD88/Geoid18 context,
native nearest-neighbor sampling, cell-center offset and the NoData/no-gap-
bridging policy remain explicit.

Eagle Avenue remains 2.680000066757202 m (8.792651137654861 ft) NAVD88 and
Island View Avenue remains 2.9000000953674316 m (9.514436008423331 ft) NAVD88.
Both are explicitly `terrain_centerline_candidate` values with confirmed
near-intersection endpoint/approach semantics. `pavement_survey` is false and
operational use is disabled; no road closure, access, flood-risk or safety
claim is derived. The compact handoff does not establish near-intersection
status for the other 143 candidates, so those remain `not_assessed` rather
than being inferred.

## SCI-002 Extension IV pavement-supported ground check

The qualified Extension IV handoff at checkpoint
`318b589c62c6e2aaa3e3c335b9d3117ba1d17d40` is consumed through
`data/research/sci-002-extension-iv/pavement-ground-consumer.json` and
validated by `scripts/validate_sci002_extension_iv.py`. The compact contract
pins the producer output hashes, public-source/rights boundary, 111 profile
rows, EPSG:26919 road/analysis context, EPSG:3857 LiDAR source context, and
ASPRS class-2 ground filtering. Raw orthophoto and EPT bytes remain outside
the engineering branch.

Eagle has 55 supported and 2 ambiguous of 57 stations; Island View has 46
supported and 8 ambiguous of 54. The 0–15 m Seaside access window and the
20 m-to-end-minus-10 m interior window remain distinct. Access/interior class-2
distributions are consistent with the existing terrain candidates, but neither
window is a pavement survey. The EPT metadata declares no vertical CRS, so the
prior GIS-005 NAVD88 qualification is retained without a new transformation.
City-plan and public HAT/SLR scenario lengths are contextual, distinct
products—not observed flooding, elevation validation, closure, safety or
forecast evidence. Corrected SCI-002 Extension V is consumed separately as
modeled road-scenario evidence, and Extension VI as dated source/infrastructure
evidence; both remain research-only with no operational eligibility.
