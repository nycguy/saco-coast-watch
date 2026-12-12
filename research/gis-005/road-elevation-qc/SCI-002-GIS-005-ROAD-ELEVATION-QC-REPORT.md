# SCI-002 / GIS-005 roadway-elevation QC

Date: 2026-12-12  
Scope: Eagle Avenue and Island View Avenue disputed low-point values, followed by a deterministic audit of all 145 Pilot 01 candidate records.

## Finding

The two disputed values are reproducible terrain elevations at the exact E911 road-centerline coordinates recorded by GIS-005. They are not evidence of a raster unit, datum-conversion, or composite-overwrite error.

| Road | Candidate coordinate, EPSG:26919 | Existing value | USGS 2020 | NOAA 2022-23 | Composite | 2020 class-2 LiDAR nearest point |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eagle Avenue | 387913.012759, 4813920.525150 | 2.6800 m / 8.79 ft | 2.6687 m / 8.75 ft | 2.6800 m / 8.79 ft | 2.6800 m / 8.79 ft | 2.6500 m / 8.69 ft at 0.576 m |
| Island View Avenue | 387901.181864, 4813993.332975 | 2.9000 m / 9.51 ft | 2.8957 m / 9.50 ft | 2.9000 m / 9.51 ft | 2.9000 m / 9.51 ft | 2.8900 m / 9.48 ft at 0.411 m |

The small differences are expected source and point-sampling differences: the source rasters are native 1 m grids, the candidate coordinate falls 0.488 m from the selected Eagle cell center and 0.359 m from the selected Island View cell center, and the nearest classified ground returns are not located exactly at the candidate coordinates. The values agree at the scale supported by the data.

## Reproducible analysis

The analysis was run with the materialized research archive and 15 original classified USGS/NOAA 2020 EPT LAZ leaves covering both candidate neighborhoods. EPT point coordinates were transformed from EPSG:3857 to EPSG:26919. Only ASPRS class 2 ground points were used for the LiDAR statistics; vegetation and other classes were not treated as ground.

The raster chain was sampled at native resolution with nearest-neighbor selection, preserving NoData rather than converting it to zero or compressing across gaps:

1. USGS South Coastal Maine 2020 1 m DEM, EPSG:26919.
2. NOAA 2022-2023 1 m topobathymetric tile covering both points, EPSG:6348.
3. Pilot 01 composite 1 m collar, EPSG:26919, with source-code raster checked at every candidate.

Project metadata records NAVD88 for both source families and identifies Geoid18 in the research package. The controlling source metadata and vertical realization must remain attached to any future derivative. No conversion between feet and metres was applied to the source values; feet shown here use the explicit factor 3.280839895013123.

The two annotated figures show both longitudinal profiles from the source line start and 40 m cross-sections centered on the candidate point. CSV files preserve every sampled coordinate and source-specific elevation.

## Location and roadway interpretation

Both candidate points lie exactly on the named E911 centerline geometry, but both are at the western endpoint of that geometry where the named street meets Seaside Avenue:

| Road | Distance from road-line start | Distance from end | Nearest adjacent road | Interpretation |
| --- | ---: | ---: | --- | --- |
| Eagle Avenue | 4.996 m | 164.871 m | Seaside Avenue at 4.977 m | intersection/approach terrain cell |
| Island View Avenue | 3.991 m | 157.642 m | Seaside Avenue at 3.974 m | intersection/approach terrain cell |

The longitudinal profiles show that each selected value is the low point at the first approximately 5 m of its source line. The records are therefore valid as terrain low-point candidates, but they are not surveyed pavement elevations, curb elevations, drainage-inlet elevations, or a closure determination. A road centerline raster cell can include an intersection throat, crown edge, roadside depression, or adjacent ground depending on the cell footprint and alignment. The available owner annotation does not provide coordinates, acquisition date, vertical datum, class, or measurement method, so it cannot be used to replace these values.

## 145-candidate systemic audit

All 145 existing candidate geometries were sampled again against the composite terrain raster and source-code raster:

* 145 of 145 reproduced the stored composite elevation to within 0.00001 m.
* 0 candidates had missing composite samples.
* 145 of 145 carried source code 2, NOAA 2022-2023, at their selected cell.
* Maximum absolute stored-versus-resampled difference: 0.00000 m.

This is a strong audit of the published candidate derivative and its composite sampling path. It does not claim that every candidate is a pavement survey point. No blanket numerical correction is scientifically justified, and no candidate elevations were changed.

## Root cause and disposition

The apparent discrepancy is a location/semantic mismatch, not a systemic terrain-raster arithmetic error. GIS-005 describes local terrain minima sampled along public centerlines. The two disputed points are near intersection endpoints, and the owner comparison values lack the metadata needed to establish that they refer to the same coordinates or vertical surface. The 8.79 ft and 9.51 ft values should remain unchanged and should continue to be labeled as terrain-cell / centerline candidates, not pavement or closure elevations.

The stale 10 m USGS-only road-profile CSV remains a separate derivative and should not be used as the authoritative value for these two candidates. The native 1 m candidate GeoJSON and the QC outputs in this handoff are the relevant evidence.

## ENG-009 implementation handoff

ENG-009 can consume this handoff without changing the production release order:

1. Keep the 145 candidate values unchanged; expose the interpretation label and research-only provenance.
2. Preserve source precedence explicitly: NOAA 2022-2023 code 2 over USGS 2020 code 1, NoData code 0, with strict source bounds and no edge replication.
3. Preserve units, CRS, vertical reference, raster cell-center offset, and sample method in any derived API or UI record.
4. Distinguish `terrain_centerline_candidate`, `near_intersection`, and `pavement_survey` states. The first two are supported here; the third is not.
5. Treat missing samples as missing and retain longitudinal gaps. Do not bridge gaps when detecting local minima.
6. Add regression coverage for both coordinates, all 145 composite matches, source-code precedence, endpoint/intersection labels, and the no-NoData-to-zero rule.

No production files, flood thresholds, deployment artifacts, or release gates were changed by this investigation.
