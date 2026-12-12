# Resource budget

## Measured acquisition

- Bounded USGS 2020 DEM crop: approximately 238 MiB on disk.
- Four NOAA 2022 topobathy tiles: approximately 178 MiB combined.
- Six NOAA/USACE 2014 tiles: approximately 84 MiB combined.
- Two 4 m NOAA NCEI BAG files: approximately 12 MiB combined.
- MGS points and road GeoJSON: under 2 MiB combined.
- Derived 10 m rasters and scenarios: compact relative to raw 1 m sources.

The raw source package is intentionally not a browser payload or a GitHub
production asset. A durable handoff should use the package artifact and
reproducible acquisition scripts; the application should publish only compact
derived products.

## Sustainability

Static products and bounded precomputed scenarios fit a zero-recurring-cost
architecture. Continuous high-resolution dynamic modeling, raw LiDAR delivery
to visitors, and unbounded on-demand SFINCS/XBeach execution do not. Use local
or already available free execution resources and publish immutable compact
products.
