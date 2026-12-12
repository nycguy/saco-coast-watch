# GIS-005 owner report — static geographic intelligence pipeline

Status: complete for the bounded static research scope; merge-ready for
Campaign V review. No production or operational integration was performed.

## Delivered

- A deterministic validation/build script for 28 compact, permission-cleared
  artifacts under `products/`, with SHA-256 artifact manifest output.
- Actual Phase III terrain-derived Pilot 01 metadata, coverage masks, road
  elevation-profile summaries and 145 native 1 m terrain-minimum candidates.
- Actual Phase IV USGS 3DHP waterbody polygons (155) and flowlines (425),
  NOAA ENC depth areas/contours/soundings, and four chart-derived coastal
  infrastructure features. Chart data retains native chart datum.
- Fifteen six-inch NAVD88 hypothetical static connectivity scenarios with
  explicit seed, resolution, NoData and non-forecast labels.
- An isolated technical map harness with lazy water/chart layers, pointer/touch
  coordinate inspection, scenario controls, offline/degraded load messaging,
  accessible profile table fallback, and explicit unavailable-state fixtures.

## Archive and provenance result

The GIS-004 private archive was retrieved through the authorized Drive
connector. The one-chunk archive is 3,949,376 bytes, matches SHA-256
`43acc9006efcdbd61afb29489685c6e181b6dd4c964d7b81c38eecbb5e4c2ec6`, and
passed ZIP integrity. The private manifest title is recorded in
`source-manifest.json`; private file identifiers and URLs are intentionally
not published.

The latest Phase III terrain branch was fetched at commit
`bb0bf59ee67a88d5993dda7b3fc41fdea09beedf`. Its actual compact derivatives and
source acquisition checksums were used without reacquiring terrain. No
separate Phase III private-manifest archive was discoverable in the verified
branch handoff or authorized Drive search; raw terrain/BAG source files remain
outside Git as required. This is an explicit provenance limitation, not an
invented archive claim.

## Scientific limits preserved

- The native terrain collar covers only 6.461% of the 113.581 km²
  computational domain; the compact package does not publish the large native
  terrain raster.
- Terrain/elevation/connectivity are labeled NAVD88/Geoid18 context. NOAA ENC
  depths remain native chart datum. No direct MLLW/NAVD88 merge or Camp Ellis
  sensor-zero conversion is made.
- Road results are terrain samples and low-point candidates, not road-surface,
  closure, access, ponding, or safety determinations.
- 3DHP geometry is authoritative current hydrography but not surveyed bankline
  or a complete ocean polygon. ENC geometry is chart context, not a continuous
  bathymetric elevation surface.
- The dynamic-model release gate remains closed. No dynamic flood prediction,
  forecast, alert, schedule, subscriber, Worker, D1, paid service, or deploy
  change was made.

## Verification

From the repository root:

```bash
python3 research/gis-005/scripts/build_products.py
python3 -m unittest discover -s research/gis-005/tests -p 'test_*.py'
python3 -m http.server 8765
```

The product suite passed 3 tests. With the Phase III handoff's pinned research
dependencies installed in ignored scratch space, the upstream suite reached
19 passing tests and one exact source-materialization error: its AOI rebuild
expects the intentionally omitted `original/aoi-coastline.geojson`. No source
was fabricated to hide that gate. Headless Chromium passed the prototype at a
1200 px desktop viewport and a 430 px mobile viewport, including scenario and
road search interactions, water layer loading, chart/infrastructure lazy
loading, and no page errors. The package contains no recurring-cost service.

See `TEST-RESULTS.md`, `source-manifest.json`, and `artifact-manifest.json` for
the durable evidence and exact artifact hashes.
