# WP04 evidence — populated historical shoreline context

Source: Maine Geological Survey Beach Mapping ArcGIS FeatureServer, read-only research acquisition:

`https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer/0/query`

The recovered Saco Bay subset was reduced to four representative LineString segments (`Hills`, `Old Orchard`, `Saco`, and `Pine Point`) with ten vertices each. The committed layer is 1,831 bytes, EPSG:4326 GeoJSON, and has SHA-256 `82e021950aa33be5814b132405591117d0915c9c3c88c21c128c3876273eb783`. Survey years and shoreline type are retained in properties. The original research response was 1,374,361 bytes with source hash `6b7161c29eb221664e1d0793b9f874c655387d1db59605fc332043ef47b703eff`; the compact subset is a bounded display representation, not a claim of complete shoreline coverage.

The map now loads the layer independently, labels it as historical context, provides a toggle and source-role popup, and continues to load alerts/cameras if the layer fails. It does not calculate erosion rates, flood depth, runup, exposure, property impacts, or current shoreline position. The layer is not an inundation forecast.

Validation: `tests/test_build_map_layers.py`, artifact assembly/verification, and the inherited map Chromium smoke. Production publication and data schedules were not changed.
