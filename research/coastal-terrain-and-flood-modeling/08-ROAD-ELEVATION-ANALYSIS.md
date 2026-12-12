# Road elevation analysis

## Method

The focus extract contains 232 public Maine E911 centerline features. Each
line is sampled every approximately 10 m against the acquired 1 m USGS 2020
DEM. The output reports minimum and maximum sampled terrain, range and unique
local minima. This is terrain intelligence, not a pavement survey.

## Actual examples

| Road/location | Minimum sampled terrain, m NAVD88 | Maximum sampled terrain, m NAVD88 | Interpretation |
|---|---:|---:|---|
| Camp Ellis Avenue, Saco | 2.44–2.92 across extracted segments | 2.93–3.03 | Low coastal road segments are identifiable, but road crown and drainage are unresolved. |
| Ferry Road, Saco | 2.29 on the lowest extracted segment | 4.68 on that segment | Terrain profile has a low section and higher spill direction. |
| Hills Beach Road, Biddeford | 2.15 on the lowest segment | 3.29 on that segment | Candidate low corridor; not a confirmed closure threshold. |
| Fortunes Rocks Road, Biddeford | 2.56–2.74 | 2.89–3.08 | Candidate low coastal access corridor. |
| West Grand Avenue, Old Orchard Beach | 0.20 on one segment | 3.74 on that segment | Strong terrain low-point signal requiring source/date and road-surface review. |
| East Grand Avenue, Old Orchard Beach | 3.44–3.82 | 3.49–3.89 | Higher than the lowest West Grand segment in this sample. |
| Ocean Park Road, Old Orchard Beach/Saco | 9.23 on the lowest OOB segment | 10.75 on that segment | Extracted road segments are not a complete Ocean Park access network. |

The full machine-readable outputs are in `processed/roads/`. A low sampled
terrain value may represent a channel, bridge, marsh edge, road shoulder,
water pixel, or centerline misalignment. It must be reviewed against the
source raster, imagery, road surface and drainage data.

## Future qualified metric

For each road segment, calculate a profile-based minimum, local depression
depth, saddle/spill elevation and a terrain-connected inundation threshold.
Publish a road exposure state only when the segment geometry, surface
classification, vertical reference, hydraulic connection and validation gate
all pass. Otherwise show a research indicator with the unresolved reason.

## Phase II Pilot 01 native-resolution result

The Pilot 01 processor uses the actual 78-feature Maine E911 extract within
the primary AOI and samples the source-preserving native 1 m terrain collar at
1 m intervals. It produced 81 intersected profile segments representing 30
named roads, 7,206 m of centerline length and 145 georeferenced local terrain
minimum candidates. The profile series and low-point GeoJSON are in
`processed/roads/`.

The results remain terrain-derived. Road crowns, curbs, pavement, driveways,
finished floors and accessibility are unresolved.
