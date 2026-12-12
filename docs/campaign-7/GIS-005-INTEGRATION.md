# ENG-008 GIS-005 consumer integration

GIS-005 is consumed as a compact, permission-cleared research handoff. The
source branch is `research/coastal-gis-integration` at
`5a840741a1871c13e6b83cd55ff0d60efa442992`; its manifest declares 27 artifacts,
25,445,058 bytes, EPSG:26919 and native vertical policies. The exact INFRA-004
archive remains private and was not copied or repackaged.

## Candidate disposition

| Candidate surface | Candidate status | Scientific boundary |
| --- | --- | --- |
| AOI/domain/land exposure | Included and hash-checked where resident | Static reference geometry only; no flood extent or property claim. |
| Historical shoreline and official marine context | Included as source-labelled vectors | Geometry/provenance context, not current shoreline or hazard extent. |
| Road profiles and 145 low-point candidates | Included as native 1 m research products | Not closure, safety, flooding or access determinations. |
| USGS 3DHP flowline and waterbody context | Included where candidate-resident | Native source geometry; no continuous bathymetry. |
| ENC infrastructure/chart products | Included where candidate-resident | Native chart datum; no cross-datum arithmetic. |
| Terrain coverage/metadata | Included with NAVD88/Geoid18 context | Coverage metadata only; no unsupported vertical transformation. |
| Six-inch scenario summary | Included as research-only metadata | No simulated inundation or operational prediction. |
| Exact `original/aoi-coastline.geojson` | Open blocker | Signed-storage transport/source materialization remains unavailable; no substitute created. |
| Resident `road-elevation-profiles.csv` | Open integrity discrepancy | Stale checksum against GIS manifest; candidate uses the matching resident JSON and labels the CSV discrepancy. |

The candidate qualifier verifies the resident publication hashes and private URL
absence. GIS-005's seven branch-only/source-derived omissions remain explicit;
they are not silently promoted into the candidate. SCI-002's MGS NSS handoff
remains research-only at EPSG:26919/NAVD88 metadata maturity and is not merged
into the operational map or notification contract.

No continuous seabed, Camp Ellis-to-Portland datum tie, calibrated flood model,
road closure, property risk or protective-feature performance claim is made.
