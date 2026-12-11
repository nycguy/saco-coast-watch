# WP06 evidence — geometry-only beach comparison

The comparison now consumes the compact MGS Beach Mapping GeoJSON at `data/map-layers/mgs-shoreline-saco-bay.geojson` (EPSG:4326, SHA-256 `82e021950aa33be5814b132405591117d0915c9c3c88c21c128c3876273eb783`). The derived endpoint bearings are:

| Survey segment | Survey year | Approximate endpoint bearing |
| --- | ---: | ---: |
| Hills | 2017 | 332.9° |
| Old Orchard | 2008 | 21.4° |
| Saco | 2007 | 359.9° |
| Pine Point | 2006 | 252.7° |

These are simple geometric bearings of the stored segment endpoints. They are not shoreline normals, incoming wave angles, refraction results, exposure coefficients, breaking-wave heights, runup, flood depth, or property impacts. The UI shows matching Old Orchard and Pine Point context where the compact subset supports it and states when no matched segment is available for the selected profile. Hampton, Higgins, Scarborough, Ferry Beach, Ocean Park, Kinney Shores, Bay View and Camp Ellis remain qualitative unless independently matched evidence is added.

Focused evidence: 18 beach/coastal-intelligence and frontend-architecture tests passed, Python compilation passed, `node --check js/coastal-intelligence.js` passed, and the repository-data build produced four valid segment bearings.
