# SacoCast Inundation Explorer

This is a local-only, compact client architecture for Ferry Beach and Camp Ellis.

## Local review

Open index.html from a static file server when one is available. Add ?fixture=1
to load the synthetic fixture. The fixture exercises the controls, grid renderer,
permanent-water exclusion, building overlay and subject-parcel highlight; it is
not a geographic result.

The default terrain-manifest.json is a pinned reuse adapter over the existing
preliminary review branch. It fetches only the selected scenario and the two
overlay files, rather than copying 97 GeoJSON layers into this branch. The
adapter is not a scientific qualification: acquisition date, stated accuracy,
point-cloud availability, water-mask QA and independent review remain release
gates. The UI labels the result as preliminary and static screening.

## Data contract

The preferred manifest contains one aligned terrain grid in metres NAVD88 and a
same-sized boolean permanent-water mask. The browser renders screened cells for
the selected surface. During recovery, the manifest may instead contain pinned
scenario-layer URLs so previously acquired artifacts can be reviewed without
duplicating them. That fallback is deliberately not release-qualified.

The configured scenario contract is 11–15 ft NAVD88 inclusive at half-inch
increments: exactly 97 scenarios.

Road and drainage analysis is tracked in road-analysis.json. Bare-earth or
threshold polygons do not establish road crown, gutter, catch-basin or driveway
elevations.

## Native point-cloud terrain scope

`build_pointcloud_dem_products.py` is the fail-closed processing entry point for
classified LAS/LAZ/COPC input. It is designed to report point density, 25 cm
cell occupancy, interpolation distance, unsupported cells, withheld-ground
validation and 25/50 cm/1 m COG outputs. It will not resample the existing 1 m
DEM and will not emit products without a real classified point cloud and
source-specific CRS/geoid review.

`pointcloud-terrain-manifest.json` records the current blocked state. NOAA
collection 10423 could not be reached from the managed environment, so the
application continues to expose the existing OGIS-derived fallback and does
not claim native 25 cm coverage.
