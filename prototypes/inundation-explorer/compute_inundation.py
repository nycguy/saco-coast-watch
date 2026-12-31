#!/usr/bin/env python3
"""Compute connected static inundation from a verified NAVD88 DEM.
Requires rasterio, scipy, numpy. DEM elevations MUST be metres NAVD88.
No inference of inundation where raster coverage or seed is absent.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.warp import transform
from scipy.ndimage import label

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dem", required=True, help="Bare-earth GeoTIFF, metres NAVD88")
    p.add_argument("--seed-lon", type=float, required=True)
    p.add_argument("--seed-lat", type=float, required=True)
    p.add_argument("--level-ft", type=float, required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--max-features", type=int, default=10000)
    a = p.parse_args()
    with rasterio.open(a.dem) as ds:
        if ds.crs is None or ds.nodata is None:
            raise SystemExit("DEM requires explicit CRS and nodata")
        if ds.width * ds.height > 30_000_000:
            raise SystemExit("Crop DEM to study area before processing")
        z = ds.read(1, masked=True)
        lon, lat = transform("EPSG:4326", ds.crs, [a.seed_lon], [a.seed_lat])
        row, col = ds.index(lon[0], lat[0])
        if not (0 <= row < ds.height and 0 <= col < ds.width):
            raise SystemExit("Known-water seed is outside DEM coverage")
        valid = ~np.ma.getmaskarray(z) & np.isfinite(z.data)
        wet = valid & (z.data <= a.level_ft * 0.3048)
        if not wet[row, col]:
            raise SystemExit("Seed cell is above selected water level or nodata; no polygon fabricated")
        components, _ = label(wet, structure=np.array([[0,1,0],[1,1,1],[0,1,0]], dtype=np.uint8))
        connected = components == components[row, col]
        seed_elevation_m = float(z.data[row, col])
        connected_fraction = float(connected.sum() / valid.sum())
        touches_boundary = bool(connected[0,:].any() or connected[-1,:].any() or connected[:,0].any() or connected[:,-1].any())
        features = []
        for geom, value in shapes(connected.astype("uint8"), mask=connected, transform=ds.transform):
            if value == 1:
                from rasterio.warp import transform_geom
                geom = transform_geom(ds.crs, "EPSG:4326", geom)
                if len(features) >= a.max_features: raise SystemExit("Too many polygon features; check connectivity and extent")
                features.append({"type":"Feature","geometry":geom,"properties":{"level_ft_navd88":a.level_ft,"model":"static-connected-4-neighbor"}})
        out = {"type":"FeatureCollection","features":features,"metadata":{"source_dem":str(a.dem),"vertical_datum":"NAVD88","dem_vertical_units":"metres","level_ft_navd88":a.level_ft,"seed_lon":a.seed_lon,"seed_lat":a.seed_lat,"wet_cell_count":int(connected.sum()),"valid_cell_count":int(valid.sum()),"connected_fraction":connected_fraction,"seed_elevation_m":seed_elevation_m,"touches_dem_boundary":touches_boundary,"seed_status":"provisional_unverified","limitations":"Static connectivity only. No wave runup, hydraulic barriers, culverts, or dynamic flow."}}
        if not features: raise SystemExit("No connected inundation polygons generated")
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        Path(a.output).write_text(json.dumps(out))
        print(f"Wrote {len(features)} polygon(s), {connected.sum()} connected 1m cells; seed elevation {seed_elevation_m:.3f}m; connected fraction {connected_fraction:.2%}; touches DEM boundary: {touches_boundary}; seed remains unverified")

if __name__ == "__main__":
    main()
