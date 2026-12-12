# Phase III Road Depression Validation

## Current inventory

The native analysis contains 81 road-profile segments across 30 named roads and 7,206 m of sampled road centerlines. It identifies 145 georeferenced terrain-minimum candidates. The profiles use native 1 m terrain sampling and report minimum and maximum terrain, local minima and related connectivity summaries.

## Qualification

The 145 points are not yet verified road depressions. They are `terrain_minimum_candidate` features. The current source package does not contain a classified point-cloud road-crown extraction or surveyed curb and drainage elevations. Therefore the candidates may include centerline misalignment, minor raster fluctuations, intersections, roadside ditches, bridge approaches, driveway transitions and actual road low points.

The correct interpretation is:

- A candidate is evidence that the sampled terrain along a public road centerline has a local minimum.
- It is not evidence of a road closure, ponding duration or passability threshold.
- Its coastal connectivity threshold is a hypothetical static terrain threshold.
- Finished floor elevation and driveway access remain unresolved without independent evidence or a user-drawn access path.

## Required validation sequence

1. Compare each candidate against a classified point cloud or road-surface survey where available.
2. Inspect orthophotography and road alignment at intersections and bridge approaches.
3. Calculate candidate depression depth relative to local spill or saddle elevations.
4. Add drainage outlet and storage analysis only when infrastructure data are available.
5. Preserve unresolved candidates rather than deleting them or promoting them to confirmed depressions.

## Application contract

The application may show these as “terrain low-point candidates” and provide a profile. It must not label them as confirmed ponding locations or road closures. The profile data and static connectivity thresholds are appropriate for an isolated research viewer at M4/M5 maturity.
