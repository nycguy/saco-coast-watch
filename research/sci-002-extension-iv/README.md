# SCI-002 Extension IV: pavement-specific elevation qualification

This directory contains the reproducible research handoff for Extension IV. It
qualifies the meaning of the Eagle Avenue and Island View Avenue centerline
terrain candidates using a 2021 Maine GeoLibrary orthophoto, the authoritative
Maine ESCB road alignment, and original USGS 2020 classified LiDAR leaves.

The result is intentionally research-only. An orthophoto-supported band is not
a surveyed pavement footprint, and class-2 LiDAR points inside that band are
reported as pavement-supported ground candidates, not pavement or curb
elevations.

Run the analysis with the locally materialized public inputs:

```text
python3 research/sci-002-extension-iv/qualify_pavement_elevation.py \
  --roads work/aoi_roads.geojson \
  --orthophoto work/ortho_target_2021.png \
  --orthophoto-bbox 387780 4813800 388150 4814100 \
  --laz work/10-310-298-506.laz work/10-310-299-506.laz \
        work/10-311-298-506.laz work/10-311-299-506.laz \
  --hat work/Coastal_Hazard_HAT_aoi.geojson \
  --slr-1-6 work/Coastal_Hazard_SLR_1_6_aoi.geojson \
  --slr-3-9 work/Coastal_Hazard_SLR_3_9_aoi.geojson \
  --out research/sci-002-extension-iv/results
```

Input provenance and limitations are documented in the Extension IV report.
The source images, LAZ files and municipal downloads remain acquisition
artifacts outside this repository; the committed CSV, JSON, test and map
outputs are the compact derived handoff.
