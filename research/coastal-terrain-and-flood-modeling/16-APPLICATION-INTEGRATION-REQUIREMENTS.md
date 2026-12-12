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
