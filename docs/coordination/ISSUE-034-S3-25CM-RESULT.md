# ISSUE-034-S3 25 cm Scope Result — Point-Cloud Qualification and Multiresolution Gate

- Scope: ISSUE-034-S3-25CM-SCOPE
- Status: implementation and fail-closed qualification contract published; native point-cloud acquisition blocked
- Branch: `codex/recovery-034-inundation-compact`
- Starting published SHA: `208b448ff64bcfedfa0f71868f38faf8d3b5e5f7`
- Starting local SHA: `a9ceec71d8629af49af9de4cd36dfcfa1adf0ae1`
- Ending local SHA: `cec8b4142df49e49a2fad1435b757788e3aa6007`
- Published ending SHA: `cb43c97f7dcb36b8d67e032d92eec0421748dfc6`
- Pull request: [#35](https://github.com/nycguy/saco-coast-watch/pull/35)
- Parent recovery issue: [#34](https://github.com/nycguy/saco-coast-watch/issues/34)

## Acquisition result

The original classified NOAA collection 10423 point cloud could not be acquired in this environment. The managed runtime has an enforced restricted network policy that excludes the NOAA S3 host, and the CUA browser reported `net::ERR_TUNNEL_CONNECTION_FAILED` for the documented collection root. No LAS, LAZ or COPC file was present in the checkout or recovered Actions artifacts. No point-cloud density, ground-point spacing or point-count statistics are therefore claimed.

Existing OGIS/USGS-derived raster artifacts were preserved as fallback evidence only. They were not treated as point-cloud input and were not resampled into a falsely measured 25 cm product.

## Implemented processing contract

`prototypes/inundation-explorer/build_pointcloud_dem_products.py` is now the fail-closed entry point for classified LAS/LAZ/COPC processing. Its declared contract requires:

- ground classifications 2 and 40 to be explicitly accounted for;
- total and ground-point density, 25 cm cell counts and direct-ground occupancy;
- interpolation distance and unsupported-area rasters;
- separate quality summaries for roads, dunes, developed properties, beaches and vegetation masks when those masks are supplied;
- 25 cm, 50 cm and 1 m products from the same classified source;
- withheld-ground RMSE, mean bias, median absolute error, 95th-percentile absolute error, seam/edge checks and source CRS/geoid review;
- compressed georeferenced output only after point-cloud and dependency gates pass.

When no point cloud is supplied, the script writes `pointcloud-terrain-manifest.json` with status `blocked_point_cloud_unavailable` and zero products. It will not accept the existing 1 m DEM as a substitute. The current environment also lacks `pdal`, `laspy` and `rasterio`; GDAL CLI and NumPy are available.

## Explorer integration

The terrain manifest now contains a multiresolution contract:

- 1 m overview: existing OGIS raster fallback, explicitly not point-cloud-derived;
- 50 cm intermediate: not generated;
- 25 cm detail: not generated;
- quality layers: not available until point-cloud acquisition and validation.

The UI displays this state and preserves the existing 97 half-inch scenarios, permanent-water policy, static-screening disclaimer, inspection behavior and full-coverage fallback. No 97 full-resolution GeoJSON layers were created.

## Verification

- `python3 -m unittest discover -s tests -q`: 234 tests passed.
- Focused explorer contract: 11 tests passed.
- `node --check prototypes/inundation-explorer/app.js` passed.
- `python3 -m py_compile prototypes/inundation-explorer/*.py` passed.
- JSON validation and `git diff --check` passed.

No browser or physical iOS test is claimed for this scope. No GitHub Actions run was initiated, rerun or edited. No paid service, credit or production deployment was used. Billing, runner-minute, artifact-cost and remaining Codex-capacity telemetry remain unavailable through the current connections.

## Genuine blocker and next safe action

The full-area native 25 cm DEM, 50 cm DEM, point-density rasters, interpolation rasters, withheld-point accuracy statistics and point-cloud road/property analysis cannot be completed honestly until an original classified point cloud is made reachable through an included/free approved route. The next safe action is to acquire the intersecting NOAA 10423 tiles (or a documented equivalent) and run the new fail-closed pipeline; do not publish a resampled raster as a native 25 cm terrain model.

The authoritative engineering framework was not modified. The existing public map remains unchanged.
