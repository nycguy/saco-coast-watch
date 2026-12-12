# GIS-005 roadway elevation QC

This package implements the SCI-002 roadway-elevation quality-control investigation registered on 2026-12-12. It is research-only and does not alter SacoCast production data or flood thresholds.

Run it with the materialized private terrain archive and the original classified 2020 EPT LAZ leaves:

```bash
python research/gis-005/road-elevation-qc/run_road_elevation_qc.py \
  --terrain-root /path/to/coastal-terrain-and-flood-modeling \
  --las-dir /path/to/ME_SouthCoastal_1_2020-laz \
  --output /tmp/sacocast-road-qc
```

Inputs remain outside this repository. The output contains source metadata, both target longitudinal and cross-sectional profiles, exact point samples, classified-ground LiDAR summaries, an annotated PNG for each road, and a 145-candidate composite audit. The procedure uses nearest-neighbor sampling at the native 1 m raster resolution, preserves NoData as missing, transforms the EPT point coordinates from EPSG:3857 to EPSG:26919, and retains class 2 ground points only for the LiDAR elevation statistics.
