# ISSUE-034 S5 — Developed-Area Terrain Priority

Status: corrected-source rerun in progress; the building source is Maine ESCB/Microdot, never OSM.

## Execution evidence

- Workflow run: [52988002060](https://github.com/nycguy/saco-coast-watch/actions/runs/52988002060)
- Workflow head: `56c5e08d703a9bd4af9beb0c1b528af4d75bf986`
- Native products artifact: [issue-034-native-dem-52988002060](https://github.com/nycguy/saco-coast-watch/actions/runs/52988002060/artifacts/18341739176)
- Artifact size: 3,144,002,175 bytes
- Artifact ZIP SHA-256: `05f384ba3054b8568c74195a6ae19a675cfdba3d94f6288d42a46e08329a42f0`
- Diagnostics artifact: [issue-034-acquisition-diagnostics-52988002060](https://github.com/nycguy/saco-coast-watch/actions/runs/52988002060/artifacts/18342901678)
- NOAA 10423 source bytes downloaded: 3,327,826,188
- Native acquisition/DEM processing wall time: 2,512.74 s
- Developed-area QA processing time: 1,010.89 s

## S5 implementation

The branch now contains `scripts/issue_034_developed_qa.py`, wired into the consolidated workflow after native 25 cm, 50 cm and 1 m DEM generation. It writes:

- `products/native-dem/developed-area-qa.json`
- `products/native-dem/developed-area-osm-source.json`

The QA schema evaluates overall AOI, paved-road masks, parking/driveway masks, building-adjacent terrain, lawn/yard and vegetation proxies, and exterior building rings at 0–0.5 m, 0.5–1 m, 1–2 m, 2–5 m and 5–10 m. It reports classified ground density, point spacing, direct cell occupancy, raster validity, interpolation distance, unsupported fraction and withheld-point errors when withheld ground points are present. It also screens localized 10 cm and 12.5 cm sampling for road, parking and building-adjacent categories while warning that finer sampling is not finer accuracy.

Building interiors are excluded. No bare-earth value is interpreted as a floor, foundation or basement elevation. Catch-basin counts are limited to verified public storm-drain features; broad pavement depressions remain separate and are not inferred as catch basins.

## Qualification boundary

## Corrected building source

The building-outline source is the existing Maine ESCB/Microdot layer used by the municipal building-overlay work: `https://gis.maine.gov/mapservices/rest/services/escb/escbContributorFeature/FeatureServer/25`. OSM building geometry is prohibited and is not used by the corrected script. Corrected workflow run [52998980638](https://github.com/nycguy/saco-coast-watch/actions/runs/52998980638) is in progress; its result will supersede the conditional source-mask statement below.

The earlier run’s Overpass public-geometry source was unavailable. Consequently:

- native LiDAR-derived DEMs and point-density/unsupported layers were still generated and uploaded;
- road fallback geometry may be used where the previously acquired road profile geometry is present;
- OSM-dependent building, parking and vegetation category statistics are marked unavailable rather than silently substituted;
- this run does not qualify building-perimeter exposure or driveway/building grading for release;
- a future run with an accessible authoritative building/parking geometry source is required to complete those developed-area masks.

Beach/dune coverage was retained but was not allowed to delay the developed-area QA stage.
