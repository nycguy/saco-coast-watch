# Island View Street Road-Derivative Identity Handoff

## Finding

The apparent Island View Street elevation conflict is a derivative identity and chainage-direction problem, not evidence of two roads or a 13-foot Island View Avenue issue.

The authoritative Maine E911 feature is OBJECTID 103539, `Island View Street`, Saco, in EPSG:26919. The recovered alignment is 113.472934929 m long. Its stored direction runs from the northwest endpoint `(388088.541, 4813505.286)` to the southeast endpoint `(388200.685, 4813489.915)`.

| Measurement | Elevation | Coordinate / sample identity | Chainage from NW | Chainage from SE |
|---|---:|---|---:|---:|
| Native raster minimum | 3.54 m NAVD88 / 11.614 ft | centerline sample `(388091.466525, 4813504.687440)`; sampled cell center `(388091.5, 4813504.5)` | 2.986130 m | 110.486805 m |
| Published low-point derivative | 3.71 m NAVD88 / 12.172 ft | `(388197.714764, 4813490.222684)` | 110.486805 m | 2.986130 m |

The native raster cell center for the 3.54 m value is 0.176927 m from the E911 centerline, consistent with a nearest-cell 1 m raster sample. The 3.71 m published point lies directly on the E911 alignment. The two measured locations are 107.170042 m apart and sit near opposite ends of the same road feature.

## Reproducible method

The profile uses the retained private terrain archive, whose complete archive SHA-256 is `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`. The archive remains private and is not redistributed.

An independent GDAL georeferenced query against the extracted native terrain GeoTIFF returned 3.539999962 m at cell center `(388091.5, 4813504.5)` and 3.710000038 m at the nearest native cell `(388197.5, 4813490.5)`. The native terrain TIFF SHA-256 is `e3b6d60dc67304510c053083a0f67dd85a5fd59676fccaabf63eb4560b9e8725`; the source-code TIFF SHA-256 is `b3c228a4da22498a0ec40fb43e0a9cb0d8a57245c38ad725b48630cb36e42faf`.

The profile generator reads the 115 retained one-metre centerline samples, measures chainage from the northwest E911 endpoint, and independently projects both verified locations onto the exact alignment. Source precedence remains USGS 2020 followed by NOAA 2022-2023. Both verified locations use source code 2, NOAA 2022-2023, in the native terrain derivative.

The product is bare-earth terrain. It is not a pavement, curb, driveway, drainage, closure, survey, or classified-LiDAR point result. The pavement qualification gate therefore remains open.

## Engineering handoff

ENG-009 may use the identity JSON, longitudinal CSV, and two rendered visuals as a sanitized research handoff. Operational products must preserve the distinction between a terrain derivative and a pavement measurement, and must not collapse chainage direction or substitute the 3.54 m cell center for the centerline sample coordinate.

## Verification

- `python3 -m py_compile build_island_view_street_derivative.py test_island_view_street_derivative.py`
- deterministic derivative identity test passed
- independent GDAL raw-raster cell queries passed
- 115 profile rows verified
- map and profile PNGs regenerated and visually inspected
- no private Drive identifiers or private raw bytes included

## Source

Maine E911 NG ROADS public ArcGIS feature service, OBJECTID 103539, queried in EPSG:26919:

`https://services1.arcgis.com/RbMX0mRVOFNTdLzd/arcgis/rest/services/Maine_E911_Roads_Feature/FeatureServer/0/query?where=OBJECTID%3D103539%20AND%20ST_FULLNAME%3D%27Island%20View%20Street%27&outFields=OBJECTID%2CST_FULLNAME%2CTOWN&returnGeometry=true&outSR=26919&f=geojson`
