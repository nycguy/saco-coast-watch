# SCI-002 Extension VII

This directory contains research-only quantitative products for historical
coastal events, AOI roadway and building exposure intelligence, monitoring
qualification, and terrain uncertainty. It does not change the production PWA.

The scripts consume already recovered private archives materialized outside the
repository. They do not download data or send correspondence.

## Reproduction

```bash
python3 scripts/event_atlas.py \
  --noaa-root /path/to/noaa/raw-archive \
  --usgs-root /path/to/usgs/raw-archive \
  --output results/historical-event-atlas.json

python3 scripts/monitoring_qualification.py \
  --ndbc /path/to/NDBC_44007_202401_D6_v00.nc \
  --forecast-root /path/to/forecast-archive \
  --output results/monitoring-history-qualification.json

python3 scripts/aoi_network_sensitivity.py \
  --roads /path/to/maine-e911-pilot01-roads.geojson \
  --aoi /path/to/primary-aoi.geojson \
  --exposure ../sci-002-extension-v/results/aoi-wide-exposure-comparison.json \
  --buildings ../sci-002-extension-vi/results/aoi-infrastructure-exposure.json \
  --output results/aoi-network-and-building-sensitivity.json
```

The current products are compact derivatives. Raw source rights, native datums,
uncertainty limitations, and production restrictions are recorded in the report,
handoff, and source manifest.
