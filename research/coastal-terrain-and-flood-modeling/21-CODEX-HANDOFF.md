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
