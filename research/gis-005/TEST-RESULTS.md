# GIS-005 verification record

| Check | Command or method | Result |
|---|---|---|
| Artifact generation and checksums | `python3 research/gis-005/scripts/build_products.py` | Passed: 27 artifacts, 25,445,058 bytes; largest artifact below 20 MiB |
| Product regression suite | `python3 -m unittest discover -s research/gis-005/tests -p 'test_*.py'` | Passed: 3 tests |
| Desktop browser smoke | Chromium 1223, 1200×900; local HTTP server | Passed: base products, water/flow layers, scenario slider, road search, no page errors |
| Mobile browser smoke | Chromium 1223, 430×900 | Passed: map width 378 px, height 282 px; touch/pointer handler present |
| Chart/infrastructure lazy layers | Chromium toggle interaction | Passed: chart context and 4 infrastructure features loaded without page errors |
| Offline/degraded contract | Optional layer fetch error path in prototype | Implemented and visible; unavailable state leaves base layers usable |
| Dynamic model gate | `products/provenance/dynamic-model-gate.json` | Correctly closed |
| Upstream Phase III research suite with pinned dependencies | From the verified research checkout: `PYTHONPATH=work/pydeps:. python3 -m unittest discover -s tests -p 'test_*.py'` | 19 passed, 1 error: `test_primary_aoi_is_valid_and_nonempty` cannot materialize the intentionally omitted `original/aoi-coastline.geojson`; no compact product was fabricated |

The package intentionally excludes the large native terrain raster and does
not claim browser validation of a full raster viewer. The actual compact
terrain metadata, masks, road profiles, hydrography, chart vectors and static
scenario summaries are validated instead.
