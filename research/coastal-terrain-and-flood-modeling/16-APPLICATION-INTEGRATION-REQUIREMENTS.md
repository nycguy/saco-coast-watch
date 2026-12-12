# Application integration requirements

The next-generation platform should consume versioned, immutable research
products rather than raw LiDAR. A publication should contain:

- manifest and SHA-256 integrity;
- terrain source, resolution, acquisition date and vertical reference;
- explicit uncertainty and maturity;
- compressed scenario tiles or vectorized road summaries;
- on-demand elevation profiles rather than a full 1 m raster payload;
- local-only saved locations wherever practical;
- a visible distinction between observed, forecast, modeled and hypothetical;
- degraded behavior when optional terrain products are absent or stale.

The production SacoCast app should initially receive only qualified regional
context. Property-specific exposure and alerts belong in the next-generation
platform after scientific gates pass. No raw personal locations should be
uploaded unnecessarily.

## Pilot 01 research contract

The first isolated viewer contract is now backed by:

- `processed/aoi/saco-pilot-01-primary-aoi.geojson`;
- `processed/roads/road-profiles-pilot01-native-1m.json`;
- `processed/roads/road-low-points-pilot01-native-1m.geojson`;
- `processed/connectivity-pilot01/scenario-summary-six-inch.json`;
- source and survey metadata in `processed/native/`.

The prototype displays feet first but retains metres and the explicit NAVD88
reference in the underlying contract. Static scenarios must be labelled
hypothetical. Ocean-connected, river-connected, combined, disconnected and
unknown classes must remain separate in any future publication.

The 1 m terrain itself should not be sent to every application visitor. A
future publication should use AOI metadata, compact road profiles, low-point
features, versioned scenario tiles and on-demand elevation windows.
