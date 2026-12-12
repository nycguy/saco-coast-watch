# Terrain Work Handoff

The current terrain branch head is `5980fc9b71f27ccbc3445e0ad05302d09c27b6d4`. It remains untouched by this assignment.

The private Drive repository can accept future Saco Pilot 01 packages under `05_TERRAIN`, `06_BATHYMETRY`, `07_ROADS`, `08_FLOOD_CONNECTIVITY`, and `09_HYDRODYNAMIC_MODELS`. Portable packages should contain a manifest, provenance, checksums, quality-control results, limitations, scripts, tests, and a deterministic reproduction note. Large native rasters, BAG products, point clouds, and model outputs should remain separate private objects or bounded package parts rather than being duplicated in Git.

Preferred formats are native GeoTIFF or Cloud Optimized GeoTIFF where appropriate, BAG for NOAA bathymetry, GeoPackage or GeoJSON for vector products, Parquet for tabular analytical products, netCDF for multidimensional observations and model outputs, and ZIP or tar.gz only as transfer envelopes. Conversion must preserve the original authoritative format.

Every future artifact must be registered before handoff. The recipient must verify the package hash before extraction and must not treat hypothetical static scenarios as dynamic forecasts or confirmed property flooding.

The current 422,154,939-byte representative terrain archive is stored as six private Drive chunks because the connector rejects a single upload above 104,857,600 bytes. Use `20-TERRAIN-CHUNK-MANIFEST.json` and `scripts/shared_data/assemble_chunks.py` to verify and reassemble it. The original archive hash is `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`.

