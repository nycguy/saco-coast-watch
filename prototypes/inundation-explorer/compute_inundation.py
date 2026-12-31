#!/usr/bin/env python3
"""Compute a static elevation screen, optionally restricted to a connected component.
The default mode is screening: all valid bare-earth cells below the selected
NAVD88 surface are returned after permanent mapped-water cells are removed. It
does not require an ocean seed. Connected is an explicit research mode and
requires a known-water seed; it must not be described as a flood forecast.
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
    default_config = Path(__file__).with_name("config.json")
    p.add_argument("--config", default=str(default_config))
    p.add_argument("--dem", required=True, help="Bare-earth GeoTIFF, metres NAVD88")
    p.add_argument("--seed-lon", type=float)
    p.add_argument("--seed-lat", type=float)
    p.add_argument("--level-ft", type=float, required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--mode", choices=("screening", "connected"), default="screening")
    p.add_argument("--water-mask", help="Aligned raster mask: nonzero cells are permanent mapped water.")
    p.add_argument("--max-features", type=int, default=10000)
    a = p.parse_args()
    config = json.loads(Path(a.config).read_text())
    scenarios = config["elevation_scenarios"]
    increment_ft = scenarios["increment_inches"] / 12
    if not (scenarios["min_ft_navd88"] <= a.level_ft <= scenarios["max_ft_navd88"]):
        raise SystemExit("Selected level is outside the authoritative scenario range")
    if abs(round((a.level_ft - scenarios["min_ft_navd88"]) / increment_ft) * increment_ft -
           (a.level_ft - scenarios["min_ft_navd88"])) > 1e-6:
        raise SystemExit("Selected level is not on the authoritative half-inch grid")
    with rasterio.open(a.dem) as ds:
        if ds.crs is None or ds.nodata is None:
            raise SystemExit("DEM requires explicit CRS and nodata")
        if ds.width * ds.height > 30_000_000:
            raise SystemExit("Crop DEM to study area before processing")
        z = ds.read(1, masked=True)
        valid = ~np.ma.getmaskarray(z) & np.isfinite(z.data)
        permanent_water = np.zeros((ds.height, ds.width), dtype=bool)
        if a.water_mask:
            with rasterio.open(a.water_mask) as mask_ds:
                if mask_ds.width != ds.width or mask_ds.height != ds.height or mask_ds.crs != ds.crs:
                    raise SystemExit("Permanent-water mask must match DEM dimensions and CRS")
                permanent_water = mask_ds.read(1) != 0
        valid &= ~permanent_water
        wet = valid & (z.data <= a.level_ft * 0.3048)
        seed_elevation_m = None
        touches_boundary = False
        if a.mode == "connected":
            if a.seed_lon is None or a.seed_lat is None:
                raise SystemExit("Connected mode requires --seed-lon and --seed-lat")
            lon, lat = transform("EPSG:4326", ds.crs, [a.seed_lon], [a.seed_lat])
            row, col = ds.index(lon[0], lat[0])
            if not (0 <= row < ds.height and 0 <= col < ds.width):
                raise SystemExit("Known-water seed is outside DEM coverage")
            if not wet[row, col]:
                raise SystemExit("Seed cell is above selected water level, permanent water, or nodata")
            components, _ = label(wet, structure=np.array([[0,1,0],[1,1,1],[0,1,0]], dtype=np.uint8))
            connected = components == components[row, col]
            seed_elevation_m = float(z.data[row, col])
            touches_boundary = bool(connected[0,:].any() or connected[-1,:].any() or connected[:,0].any() or connected[:,-1].any())
        else:
            connected = wet
        connected_fraction = float(connected.sum() / valid.sum()) if valid.any() else 0.0
        features = []
        for geom, value in shapes(connected.astype("uint8"), mask=connected, transform=ds.transform):
            if value == 1:
                from rasterio.warp import transform_geom
                geom = transform_geom(ds.crs, "EPSG:4326", geom)
                if len(features) >= a.max_features: raise SystemExit("Too many polygon features; check connectivity and extent")
                features.append({"type":"Feature","geometry":geom,"properties":{"level_ft_navd88":a.level_ft,"model":"static-connected-4-neighbor" if a.mode == "connected" else "static-elevation-screening"}})
        out = {"type":"FeatureCollection","features":features,"metadata":{"source_dem":str(a.dem),"vertical_datum":"NAVD88","dem_vertical_units":"metres","level_ft_navd88":a.level_ft,"mode":a.mode,"connectivity_required":a.mode == "connected","permanent_water_mask":a.water_mask is not None,"seed_lon":a.seed_lon,"seed_lat":a.seed_lat,"wet_cell_count":int(connected.sum()),"valid_cell_count":int(valid.sum()),"connected_fraction":connected_fraction,"seed_elevation_m":seed_elevation_m,"touches_dem_boundary":touches_boundary,"seed_status":"provisional_unverified" if a.mode == "connected" else "not_used","limitations":"Static elevation screening only. No wave runup, hydraulic barriers, culverts, dynamic flow, forecast skill, or property-depth guarantee."}}
        if not features: raise SystemExit("No connected inundation polygons generated")
        Path(a.output).parent.mkdir(parents=True, exist_ok=True)
        Path(a.output).write_text(json.dumps(out))
        print(f"Wrote {len(features)} polygon(s), {connected.sum()} connected 1m cells; seed elevation {seed_elevation_m:.3f}m; connected fraction {connected_fraction:.2%}; touches DEM boundary: {touches_boundary}; seed remains unverified")
if __name__ == "__main__":
    main()
