# GIS-005 technical map prototype

This is an isolated, non-production smoke harness for the compact GIS-005
products. It exercises layer loading, CRS-aware drawing, scenario selection,
map touch/pointer inspection, lazy water/chart layers, and a table fallback.

From the repository root:

```bash
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/research/gis-005/prototype/`.

The prototype deliberately shows an unavailable state for the large native
terrain raster and for dynamic flood prediction. It does not issue forecasts,
warnings, road closures, property predictions, or safety advice.
