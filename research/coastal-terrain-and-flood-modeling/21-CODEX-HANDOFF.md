# Codex handoff

## Baseline and branch

- Repository: `nycguy/saco-coast-watch`
- Baseline branch: `implementation/coastal-platform-campaign-3`
- Baseline SHA: `afef969b6ff329846a3a14a28637159dbfd0845b`
- Research branch: `research/coastal-terrain-and-flood-modeling`
- Durable GitHub checkpoint: `cdaec3db67815371377914efb2e17acfbe44957b`
- Production and active implementation branches were not modified.

The checkpoint contains the handoff documents, source metadata, bounded vector
extracts, derived tabular summaries, processing scripts, tests and checksums.
Large raw rasters, BAGs and derived GeoTIFFs remain outside Git history by
design; the acquisition script and exact source manifest reproduce them.

## Reproduce

```bash
cd research/coastal-terrain-and-flood-modeling
python -m pip install rasterio==1.4.3 pyproj==3.7.1 shapely==2.1.2
python scripts/acquire_geospatial_sources.py
python scripts/build_terrain_products.py
python scripts/road_elevation_profiles.py
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/run_static_scenarios.py
```

For Phase II Pilot 01, continue with:

```bash
python scripts/build_saco_pilot_aoi.py
python scripts/build_native_pilot_terrain.py
python scripts/road_profiles_pilot01_native.py
python scripts/native_connectivity_pilot01.py
python -m unittest discover -s tests -p 'test_*.py' -v
```

The isolated browser prototype is served from the research package root with
`python -m http.server 8765`, then opened at `/prototype/`.

The acquisition script is bounded and idempotent. It uses the public source
URLs recorded in the manifest. Large raw files should be kept in a research
artifact, not committed to the application repository.

## Integration order

1. Qualified terrain/elevation lookup.
2. Road profiles and low-point discovery.
3. Connected static scenarios with explicit uncertainty.
4. January 2024 terrain and impact reconstruction.
5. Interactive research maps.
6. Location/access analysis, local-only saved locations.
7. SFINCS/XBeach/HEC-RAS experiments.
8. Independent multi-event calibration and release review.

## Non-negotiable restrictions

Do not deploy, merge to `main`, modify Workers/D1/subscribers/schedules, send
notifications, or present these outputs as property-specific forecasts. Do
not convert Portland MLLW thresholds into NAVD88 terrain values without a
supported local datum transformation. Do not treat a low road cell or building
intersection as a closure or flood confirmation.

## Phase II checkpoint summary

- Primary AOI: approximately 0.630 km².
- 5 km buffered computational domain: approximately 98.18 km².
- Native terrain collar: 2,541 × 2,888 cells at 1 m.
- Native road profiles: 81 segments, 30 named roads, 7,206 m of centerline and 145 low-point candidates.
- Static connectivity: ocean, river, combined and disconnected masks at 15 exact six-inch NAVD88 increments.
- Remaining gates: hydrography and ENC cross-check, source-date and vertical uncertainty, drainage/structure inventory, historical validation, dynamic calibration and browser smoke testing.
