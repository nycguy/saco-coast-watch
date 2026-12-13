# SCI-002 Extension IV: pavement-specific elevation qualification

Date: 2026-12-13 UTC  
Branch: `research/coastal-science-campaign-2`  
Scope: Eagle Avenue and Island View Avenue, Camp Ellis, Saco, Maine

## Executive finding

The new evidence supports the existing 8.79 ft Eagle Avenue and 9.51 ft
Island View Avenue values as reproducible low terrain candidates at the named
road endpoints. It does not justify relabeling either value as a surveyed
pavement elevation or replacing it with a single new number.

The state orthophoto shows that the centerlines follow visible paved road
surfaces, but the west ends are intersection approaches at Seaside Avenue and
the visible pavement edge is not consistently separable from sand, shoulders,
driveways, vegetation, and intersection geometry. A conservative orthophoto
test classified 55 of 57 Eagle stations and 46 of 54 Island View stations as
visible pavement-supported stations. The remaining stations are explicitly
ambiguous rather than inferred.

Class-2 LiDAR points inside the median orthophoto-supported bands provide a
useful independent check. They are still ground returns, not pavement surveys.
The 0-15 m access window contains the disputed low areas; the interior road
segments are materially higher. This is the important semantic result: a
centerline low point at the Seaside approach should not be compared directly
with an interior-pavement or crown measurement.

## Pavement-supported LiDAR evidence

All elevations below are the supplied LiDAR z values in metres, with feet shown
only using 3.280839895013123. The source EPT exposes horizontal EPSG:3857 and
was transformed to EPSG:26919 for alignment. The EPT metadata does not declare
a vertical CRS. The earlier GIS-005 source qualification remains the governing
vertical-reference record for the existing composite values; this extension
does not invent a new vertical transformation.

| Road and window | Orthophoto band | Ground returns | Minimum | P05 | Median | P95 | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eagle, Seaside access 0-15 m | -2.80 to +3.65 m | 64 | 2.65 m / 8.69 ft | 2.67 / 8.76 ft | 2.80 / 9.19 ft | 3.47 / 11.38 ft | 3.57 / 11.71 ft |
| Eagle, interior 20 m to 10 m before end | -2.80 to +3.65 m | 1,848 | 4.07 m / 13.35 ft | 4.49 / 14.73 ft | 5.06 / 16.60 ft | 5.49 / 18.01 ft | 5.69 / 18.67 ft |
| Island View, Seaside access 0-15 m | -4.08 to +3.50 m | 74 | 2.84 m / 9.32 ft | 2.87 / 9.42 ft | 2.94 / 9.65 ft | 3.03 / 9.94 ft | 3.13 / 10.27 ft |
| Island View, interior 20 m to 10 m before end | -4.08 to +3.50 m | 1,833 | 3.28 m / 10.76 ft | 3.97 / 13.02 ft | 4.39 / 14.40 ft | 6.85 / 22.47 ft | 7.02 / 23.03 ft |

The disputed candidates remain unchanged:

| Road | Existing composite candidate | New access-window median | Interpretation |
| --- | ---: | ---: | --- |
| Eagle Avenue | 2.680 m / 8.79 ft | 2.80 m / 9.19 ft | Consistent access-area ground evidence; not a pavement survey |
| Island View Avenue | 2.900 m / 9.51 ft | 2.94 m / 9.65 ft | Consistent access-area ground evidence; not a pavement survey |

The small differences are expected from point locations, road crown and edge
geometry, the finite LiDAR footprint, and the fact that a class-2 return is a
ground classification rather than a pavement-material classification. The
existing exact-coordinate raster and nearest-return results from GIS-005 are
therefore retained as the authoritative candidate records.

## Method and reproducibility

The script `qualify_pavement_elevation.py` performs the following deterministic
steps:

1. Reads the Maine ESCB road geometry in EPSG:26919 and uses the first
   authoritative feature for each named road.
2. Samples the 0.15 m Maine GeoLibrary 2021 coastal orthophoto every 3 m,
   using signed cross-road offsets from -10 m to +10 m.
3. Requires the centerline pixel to be neutral, bright visible pavement before
   accepting a contiguous cross-section run. The criterion is a screening
   method, not a cadastral or engineering edge extraction.
4. Uses the median accepted left and right offsets as the road-level band.
5. Reads the original USGS EPT LAZ leaves, retains ASPRS class 2 only,
   transforms horizontal coordinates from EPSG:3857 to EPSG:26919, rejects
   points beyond either road endpoint, and computes access and interior
   distributions.
6. Preserves missing or ambiguous orthophoto stations. No station is bridged,
   and no NoData value is converted to zero.

The committed outputs are:

- `results/pavement-profile.csv`, station-level image classification and
  signed offsets;
- `results/pavement-metrics.json`, LiDAR counts and distributions;
- `results/municipal-comparison.json`, exact centerline intersections with
  public Climate Ready Coast hazard polygons;
- `results/pavement-stations-map.png`, orthophoto-backed map with road
  alignments, accepted stations, and the two existing candidate markers;
- `test_qualify_pavement_elevation.py`, deterministic tests for alignment
  normals, image georeferencing, visible-pavement/no-data behavior, and the
  explicit research-only path.

Run command and public source identifiers are preserved in `README.md` and the
source manifest below. The raw image and LAZ leaves are not duplicated in the
repository.

## Authoritative source chain

Retrieved 2026-12-13 UTC for this extension:

- Maine ESCB Roads, FeatureServer layer 15: `https://gis.maine.gov/mapservices/rest/services/escb/escbContributorFeature/FeatureServer/15`.
- Maine GeoLibrary South Coast 2021 orthophoto ImageServer:
  `https://gis.maine.gov/image/rest/services/Coastal/orthoCoastalSouthCoast2021/ImageServer`.
- USGS South Coastal Maine 2020 EPT metadata:
  `https://s3-us-west-2.amazonaws.com/usgs-lidar-public/ME_SouthCoastal_1_2020/ept.json`.
- USGS EPT leaves used: `10-310-298-506`, `10-310-299-506`,
  `10-311-298-506`, and `10-311-299-506`.
- City of Saco, *Climate Adaptation & Action Plan Final*, PDF:
  `https://cms1files.revize.com/sacome/Climate%20Adaptation%20%26%20Action%20Plan%20Final.pdf`.
- SMPDC Climate Ready Coast map item: `https://www.arcgis.com/home/item.html?id=169dca771b87461badd414b687353806`.
- Public Climate Ready Coast hazard services:
  `Coastal_Hazard_HAT`, `Coastal_Hazard_SLR_1_6`, and
  `Coastal_Hazard_SLR_3_9` under
  `https://services.arcgis.com/EDmXP1QjmSmZlvBw/arcgis/rest/services/`.
- Public SMPDC/GEI project page:
  `https://waterfront.geiconsultants.com/projects/vulnerability-assessments-in-southern-maine/`.

## Independent municipal comparison

The 2024 City plan is a valid independent exposure comparison, but not a
pavement-elevation validation. Its modeled scenarios are 1% annual chance
storm surge plus 1.6 ft of sea-level rise and plus 3.0 ft of sea-level rise.
The plan says these are high-tide inundation scenarios, and that the sea-level
rise layers do not account for wave action or precipitation. It identifies the
SMPDC 2022 Coastal Economic Resilience Assessment, Phase 2 as the source for
Map 14 and Table 7, and identifies that source as unpublished.

Table 7 reports:

| Road | 1.6 ft scenario | 3.0 ft scenario |
| --- | ---: | ---: |
| Eagle Avenue | 39.7 ft of roadway | 52.8 ft |
| Island View Avenue | 65.5 ft of roadway | 81.9 ft |
| Island View Street | no reported length | 52.5 ft |
| Seaside Avenue | 4,896.8 ft | 7,777.4 ft |

This is consistent with both disputed roads being access-sensitive and with
Island View Avenue having more reported vulnerable length than Eagle Avenue.
It does not establish the elevation, vertical datum, road surface, water depth,
or flood observation at either candidate coordinate.

The public Climate Ready Coast map provides an additional, independently
published context layer. Its public road-vulnerability records identify the
Saco Eagle Avenue and Island View Avenue segments as `VA_Score=4` in the
`HAT Plus 3.9 Feet` tidally connected category. Direct geometry tests against
the published hazard polygons returned:

| Public polygon layer | Eagle Avenue | Island View Avenue |
| --- | ---: | ---: |
| HAT | 0.0 ft of exact centerline intersection | 0.0 ft |
| HAT + 1.6 ft | 0.0 ft | 0.0 ft |
| HAT + 3.9 ft | 32.8 ft | 54.3 ft |

The zero results are not proof of no hazard. They reflect exact line/polygon
geometry in the public service and its published resolution. The public HAT
and HAT+3.9 products are also not the same scenarios as the City plan's 1%
annual chance storm surge plus 1.6 ft and 3.0 ft products. The comparison is
therefore contextual and implementation-ready, not a cross-product numerical
validation.

The older public SMPDC/GEI Economic Resilience Assessment web application was
also checked. Its public `Roads_1_6` and `Roads_3_0` layers contain York County
towns but no Saco records. They are not used as Saco evidence.

## Remaining gates and owner dependencies

No new evidence in this extension closes the continuous-bathymetry, Camp Ellis
vertical-reference, independent historical high-water-mark, or dynamic wave
model gates. Those gates remain at their prior verified state. Repeating their
bulk acquisition would not add evidence.

Two exact owner requests remain necessary:

1. Please provide the original state LiDAR map or export used for the owner
   screenshot, including service URL, layer name, coordinates or feature
   export, acquisition date, horizontal and vertical CRS/datum, geoid, point
   classification, and measurement method. Without this metadata, the
   screenshot cannot replace the reproducible 8.79 ft and 9.51 ft candidates.
2. Please provide the source GIS package and metadata used for City CAAP Map
   14/Table 7, including segment IDs, the 1% annual chance storm-surge plus
   1.6 ft and 3.0 ft inundation polygons or depths, terrain/road source,
   horizontal and vertical references, scenario date/version, geometry
   precision, and redistribution terms. The public plan identifies this as an
   unpublished SMPDC 2022 Phase 2 source, so the underlying layer cannot be
   silently reconstructed from the reported road-length table.

## ENG-009 handoff

ENG-009 may consume this evidence without changing the production release
order:

- Preserve the two existing values and the 145/145 GIS-005 composite audit.
- Add the research-only labels `terrain_centerline_candidate`,
  `near_intersection`, and `pavement_supported_ground_check`.
- Do not expose the access-window median as a pavement elevation or use it to
  alter flood thresholds.
- Keep ambiguous orthophoto stations and no-data observations explicit.
- Preserve source URLs, retrieval date, CRS, units, EPT leaf IDs, class filter,
  orthophoto band offsets, and access/interior window definitions.
- If owner metadata later proves that a comparison measurement is a true
  pavement survey at a known coordinate and vertical datum, compare it at the
  same location and surface class. Do not compare an intersection throat with
  an interior crown or shoulder measurement.

No production files, flood thresholds, deployment artifacts, or engineering
branch files were changed by this extension.
