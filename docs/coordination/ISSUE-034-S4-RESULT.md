# ISSUE-034-S4 Native 25 cm DEM Result

Status: generated, artifacted, and retained for review. This report does not authorize production release.

## Execution

- Branch: `codex/recovery-034-inundation-compact`
- Processing commit: `389069b55b951e5a35ce2b8e18d374b64e86970f`
- Workflow run: [52974020716](https://github.com/nycguy/saco-coast-watch/actions/runs/52974020716)
- Source: NOAA NGS Topobathy LiDAR Coastal Maine collection 10423
- Selected original classified point-cloud tiles: 72
- Downloaded source bytes: 3,327,826,188
- Processing wall time: 4,162.16 seconds
- Verified toolchain: PDAL 2.10.2, GDAL 3.13.4, Rasterio 1.5.2, laspy 2.7.0 with lazrs 0.8.2, NumPy 2.5.5, SciPy 1.18.1, PyProj 3.8.0, Shapely 2.2.0, GeoPandas 1.2.1.

## Products

The run generated native classified-ground products at 25 cm, 50 cm, and 1 m in EPSG:26919 with NAVD88/Geoid18 source lineage. It also generated point-count/occupancy, nearest-ground-distance, interpolation-distance, unsupported-cell masks, acquisition manifest, scientific QA and SHA-256 checksums.

Artifact: [issue-034-native-dem-52974020716](https://github.com/nycguy/saco-coast-watch/actions/runs/52974020716/artifacts/18337412487)

- Artifact size: 3,143,999,938 bytes
- Artifact SHA-256: `b4af1de70901abe4aee2f5d58c1cc1004591a4dedf69966972d144811285f784`
- Artifact retention: 7 days, per the authorized review run

## Scientific boundary

The products are point-cloud-derived and are not upsampled from the prior 1 m raster. Direct classified-ground cell occupancy and interpolation-support layers are included. The workflow reports vertical accuracy and withheld-point statistics only when supported by source withheld-ground points; independent scientific review, road-feature verification, permanent-water qualification, durable COG hosting, application loading, browser qualification and production release remain open.

## Implementation boundary

The PR retains the prior preliminary explorer fallback and its release safeguards. Native COG delivery should be wired to durable storage and independently reviewed before enabling it as the analytical surface. The workflow is manual-only and does not deploy production services or commit large binary datasets to Git history.
