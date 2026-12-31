# ISSUE-034 S6 — Developed-Area Analysis and High-Resolution Explorer

Status: analytical checkpoint complete; isolated preliminary explorer candidate published from the recovery branch. This is a static terrain-screening product, not a flood forecast, road-closure product, or building-floor assessment.

## Recovered products and durable delivery

The existing S5 native products were reused. NOAA classified LiDAR was not downloaded again and no DEM was regenerated.

- Recovery workflow: [53056001228](https://github.com/nycguy/saco-coast-watch/actions/runs/53056001228)
- Existing native artifact: [issue-034-native-dem-52988002060](https://github.com/nycguy/saco-coast-watch/actions/runs/52988002060/artifacts/18341739176)
- Artifact ID: `18341739176`; size: `3,144,002,175` bytes
- Artifact ZIP SHA-256: `05f384ba3054b8568c74195a6ae19a675cfdba3d94f6288d42a46e08329a42f0`
- Acquisition diagnostics: [artifact 18342901678](https://github.com/nycguy/saco-coast-watch/actions/runs/52988002060/artifacts/18342901678)
- Durable terrain delivery commit: [`ee40482f42168b622b2942be19bd6595e1c4b058`](https://github.com/nycguy/saco-coast-watch/commit/ee40482f42168b622b2942be19bd6595e1c4b058) on `terrain-delivery-034`
- Analysis artifact: [18367512911](https://github.com/nycguy/saco-coast-watch/actions/runs/53056001228/artifacts/18367512911), SHA-256 `45e10921f1d173e717b8f16ab80ad875fcccc8d5d2d7211b7090fe2d5aa1e39a`

Durable, immutable raw references:

- [25 cm tile index](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/terrain-tile-index-25cm.json) — 1,152 tiles, 512×512 cells, centimetre NAVD88 values plus permanent-water mask
- [1 m tile index](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/terrain-tile-index-1m.json) — 72 overview tiles
- [Terrain quality report](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/analysis/terrain-quality-report.json)
- [Road-surface analysis](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/analysis/road-surface-analysis.json)
- [Building-adjacent analysis](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/analysis/building-adjacent-analysis.json)
- [Microsoft analytical buildings](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/buildings.geojson)
- [USGS NHD permanent-water mask](https://raw.githubusercontent.com/nycguy/saco-coast-watch/ee40482f42168b622b2942be19bd6595e1c4b058/terrain-delivery/issue-034/permanent-water.geojson)

This branch delivery is durable after Actions artifacts expire because the outputs are committed to the Git repository. The large native ZIP remains the recoverable source artifact; the public explorer consumes the tiled derivatives rather than a multi-gigabyte download.

## Actual terrain quality

The recovered QA artifact contains no withheld ground-point coordinates and therefore cannot supply a withheld-point RMSE, bias, median absolute error, or 95th-percentile absolute error. Those values are reported as unavailable, not zero. There is no independent point-wise vertical validation in this run.

| Population | Ground density | Median spacing | P95 spacing | Direct 25 cm occupancy | Valid DEM | Interpolation distance median / P95 | Unsupported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Project AOI | 3.9159 pts/m² | 23.09 cm / 9.09 in | 52.50 cm / 20.67 in | 21.175% | 82.6827% | 29.31 cm / 11.54 in; 89.80 cm / 35.35 in | 17.3173% |
| Paved roads (available road mask) | 9.6195 pts/m² | 19.00 cm / 7.48 in | 26.87 cm / 10.58 in | 47.0882% | 99.7593% | 23.77 cm / 9.36 in; 77.00 cm / 30.31 in | 0.2407% |

Project ground count was 62,508,987; the available paved-road mask contained 85,417 points. The project-wide values are not substituted for developed-area values. Driveway/parking, building-adjacent, lawn/yard and vegetation-category point statistics are unavailable because the recovered QA run did not contain usable geometry for those categories. Road and building results below are therefore explicitly limited to their supported geometry and bare-earth raster evidence.

Validation distinctions:

- Independent delivery checks: verified the recovered artifact digest, EPSG:26919/NAVD88 provenance, output schemas, immutable HTTP availability, tile count, tile byte layout and exact decoded tile size.
- Internal consistency: checked direct-cell occupancy, interpolation distance, valid/unsupported masks and cross-resolution tile decoding.
- Withheld-point validation: not performed; no withheld ground points were present (`0` points, RMSE/bias/absolute-error percentiles unavailable).

## Road-surface interpretation

The 25 cm analysis used the acquired 25 cm road-profile geometries for Island View Avenue, Eagle Avenue and Surf Street. Profiles use robust local terrain summaries and preserve raw localized minima. `Representative`, `crown proxy` and `gutter proxy` are terrain-derived statistics, not pavement, curb, drainage-inlet or survey measurements. A localized minimum is never treated as the onset of widespread street inundation.

| Road | Raw minimum | Representative centerline | Terrain-derived crown proxy | Broader depression floor | Flagged profile samples |
| --- | ---: | ---: | ---: | ---: | ---: |
| Island View Avenue | 9.42 ft NAVD88 | 14.80 ft | 22.47 ft | 13.12 ft | 41 |
| Eagle Avenue | 8.77 ft | 16.53 ft | 18.21 ft | 13.71 ft | 66 |
| Surf Street | 11.71 ft | 13.81 ft | 14.79 ft | 12.81 ft | 225 |

The very high Island View crown proxy is a segment maximum over changing terrain, not a defensible surveyed road crown. The road JSON contains the longitudinal samples and transverse cross sections needed for review; it does not justify identifying a catch basin, gutter, driveway transition or intersection without infrastructure geometry or field confirmation. Island View Street and Camp Ellis Avenue remain represented only by the earlier 1 m/recovered centerline evidence, not by a new 25 cm acquired road geometry, and are not overstated as completed 25 cm analyses.

### Island View Avenue case study

For the available Island View Avenue profile segment, the raw minimum is **2.8717 m / 9.42 ft NAVD88 (113.06 in)**. The representative centerline terrain statistic is **4.5117 m / 14.80 ft**. The broader-depression floor is **3.9990 m / 13.12 ft**. At the low end of the profile, representative transverse sections include:

- station 0.25 m: raw 2.9517 m / 9.68 ft; representative 3.0117 m / 9.88 ft; crown proxy 3.0317 m / 9.94 ft; gutter proxy 2.9653 m / 9.73 ft;
- station 4.49 m: raw 2.8612 m / 9.39 ft; representative 2.8917 m / 9.49 ft; crown proxy 2.9119 m / 9.55 ft; gutter proxy 2.8745 m / 9.43 ft.

The local minimum is roughly **7.4 in below** the representative centerline statistic and the broader depression floor is roughly **20.1 in below** it. The available evidence does not identify number 19 specifically, does not provide a parcel/building-address match, and does not distinguish a catch basin from a gutter depression or broader street depression. The correct finding is therefore: **a low terrain feature is present, but its infrastructure interpretation is unresolved**. Adjacent-driveway and building-adjacent elevations are not available for an address-specific claim. Confidence is moderate for the bare-earth raster support and low for pavement/drainage interpretation. The raw longitudinal and transverse geometry are preserved in the road-surface JSON for annotation without altering the original DEM.

## Building-adjacent terrain

Microsoft US Building Footprints Maine archive was retrieved from the requested archive URL, with observed archive SHA-256 `c179d74f983241efedeef0409600b418555a66695e211c33dc7a531dcb0a364c`, yielding 1,216 analytical building polygons. The polygons are analytical geometry; cartographic display can use a different overlay. The source archive is retained with attribution/redistribution obligations; no municipal authoritative building vector was demonstrated to be better in this run. Overpass was not used as a critical dependency.

The following are summaries of exterior bare-earth terrain only. “Median” is the median across supported buildings of the per-building band median; minimum and maximum are extrema across supported building summaries. They are not floor, basement, foundation or entrance elevations. Static depths are screening proxies at the selected water surface, not building-flood claims.

| Exterior band | Supported buildings | Min ground (m) | Median ground (m) | Max ground (m) | Maximum static proxy at 11–15 ft |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–0.5 m | 1,160 | 1.288 | 6.318 | 24.681 | 1.50, 1.80, 2.11, 2.41, 2.72 ft |
| 0.5–1 m | 1,160 | 1.278 | 6.281 | 24.140 | 1.57, 1.87, 2.18, 2.48, 2.79 ft |
| 1–2 m | 1,161 | 1.198 | 6.257 | 23.975 | 1.62, 1.93, 2.23, 2.54, 2.84 ft |
| 2–5 m | 1,163 | -1.719 | 6.233 | 23.331 | 5.07, 5.37, 5.68, 5.98, 6.29 ft |
| 5–10 m | 1,166 | -1.767 | 6.114 | 22.061 | 4.97, 5.27, 5.58, 5.88, 6.19 ft |

Negative extrema and extreme edge slopes in the wider rings are low-confidence outliers caused by water/edge/nodata interactions and require review before being used for property-level conclusions. Building interiors are excluded, and no interior flooding, floor elevation, foundation elevation or basement condition is claimed.

## Finer-resolution feasibility

The recovered screening evaluated 10 cm and 12.5 cm sampling on the available road category only. Both resolutions reuse the same ground observations and therefore do not create new accuracy:

- 10 cm: 85,417 points; 9.6195 pts/m²; direct occupancy 9.414%; median spacing 19.0 cm; not meaningful as a finer terrain product.
- 12.5 cm: 85,417 points; 9.6195 pts/m²; direct occupancy 14.500%; median spacing 19.0 cm; not meaningful as a finer terrain product.

No building-adjacent fine-resolution evidence was present. Finer localized processing is deferred until point-cloud support and geometry justify it; roads, gutters, drainage features and driveways remain the proper priority.

## Explorer implementation and verification

The recovery branch now contains the native tiled explorer integration. It uses the native 25 cm terrain for detail, 1 m terrain for overview, visible-tile filtering, gzip-compressed 512×512 centimetre grids, dynamic threshold rendering, permanent-water exclusion, analytical building overlays, aerial/street basemaps and the existing parcel overlay. It exposes all 97 elevations from 11–15 ft NAVD88 in half-inch increments and provides ground-elevation/potential-depth inspection using the same loaded native tile surface. It does not generate 97 full-resolution GeoJSON files.

Verification performed:

- Hosted workflow completed successfully: artifact recovery, diagnostic retry, analysis, durable publication and small analysis-artifact upload.
- `node --check prototypes/inundation-explorer/app.js`, Python compilation and `git diff --check` passed.
- Immutable raw checks returned HTTP 200 for both tile indexes, all analysis JSON, building GeoJSON and water GeoJSON. A sample 25 cm tile decoded to the expected 786,432-byte payload.
- Shared Chromium rendered the explorer, accepted the 14 ft scenario control, showed the 97-scenario list, loaded 72 native 1 m tiles and opened a native terrain elevation/depth inspection popup. This is browser emulation, not physical iOS Safari testing.
- The pre-existing unit test fixture `prototypes/inundation-explorer/terrain-grid.json` is malformed binary JSON in the recovery branch; the legacy suite cannot be used as a passing gate until that unrelated fixture is repaired. This is recorded rather than hidden.

Shared Chromium visually verified the app on the Cloud computer's localhost route. The environment's active HTTPS portal for that same listener is [the isolated review candidate](https://bcc529a250688191aafe8ba180a94847--8765--preview.chatgpt.site/prototypes/inundation-explorer/); its route is recorded by the Cloud environment status. A production GitHub Pages URL is not claimed until PR #35 is reviewed/merged and the Pages deployment is observed. Production safeguards and rollback remain the branch/PR boundary.

## Remaining limitations and resource use

The work reused the 3.14 GB native artifact and existing diagnostics; it did not repeat NOAA acquisition or DEM generation. The S6 hosted run produced 1,152 25 cm tiles, 72 1 m tiles, 1,216 building features and 32 permanent-water features. Remaining limitations are: no withheld-point vertical accuracy, no field/municipal pavement or drainage survey, incomplete 25 cm road geometry for Island View Street/Camp Ellis Avenue, no authoritative driveway/parking geometry, no address-specific number-19 match, no physical iOS Safari test, and no production Pages publication from this recovery branch. These are scientific boundaries, not silently substituted project-wide averages.
