#!/usr/bin/env python3
"""Build the application-ready hybrid terrain and inundation layers.

The native NOAA products are deliberately kept out of the browser.  This job
uses the 25 cm product only in a small patch around 19 Island View Ave, the
50 cm product east of Seaside Avenue, and the existing 1 m terrain elsewhere.
The scenario polygons are regenerated from that same hybrid surface so the
depth probe and blue shading cannot silently disagree.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import re
import struct
import zlib
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import shapes
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import transform as shapely_transform, unary_union


CRS = "EPSG:26919"
HOUSE_X = 388026.994046835
HOUSE_Y = 4813982.98924978
HOUSE_HALF_SIZE_M = 300.0

# A centerline approximation of Seaside Avenue, sampled from the public OSM
# road geometry.  The road is nearly north/south in this AOI; the east-side
# test interpolates its easting by northing so the boundary follows the bend.
SEASIDE_LINE = [
    (-70.38508, 43.46670),
    (-70.38613, 43.47115),
    (-70.38620, 43.47557),
    (-70.38620, 43.49500),
]


def parse_terrain(html: str) -> tuple[dict, np.ndarray]:
    match = re.search(r"const terrain=", html)
    if not match:
        raise ValueError("index.html does not contain embedded terrain")
    decoder = json.JSONDecoder()
    terrain, _ = decoder.raw_decode(html[match.end() :])
    raw = base64.b64decode(terrain["data"])
    values = np.frombuffer(zlib.decompress(raw), dtype="<i2").copy()
    expected = int(terrain["width"]) * int(terrain["height"])
    if values.size != expected:
        raise ValueError(f"embedded terrain has {values.size} cells, expected {expected}")
    return terrain, values.reshape((terrain["height"], terrain["width"]))


def read_native(path: Path, bounds: tuple[float, float, float, float], shape_out: tuple[int, int]) -> np.ndarray:
    with rasterio.open(path) as src:
        window = from_bounds(*bounds, transform=src.transform)
        masked = src.read(
            1,
            window=window,
            out_shape=shape_out,
            resampling=rasterio.enums.Resampling.average,
            masked=True,
        )
        values = np.asarray(masked.filled(np.nan), dtype="float32")
    values[~np.isfinite(values)] = -327.68
    return np.rint(values * 100.0).astype("int16")


def compress_grid(path: Path, values: np.ndarray) -> None:
    path.write_bytes(zlib.compress(values.astype("<i2", copy=False).tobytes(), level=9))


def grid_bounds(terrain: dict) -> tuple[float, float, float, float]:
    return tuple(float(v) for v in terrain["bounds"])


def line_x_at_y(y: np.ndarray) -> np.ndarray:
    to_utm = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    points = np.array([to_utm.transform(lon, lat) for lon, lat in SEASIDE_LINE])
    # The line points are ordered south to north.  Clamp at the endpoints.
    return np.interp(y, points[:, 1], points[:, 0])


def zone_masks(terrain: dict) -> tuple[np.ndarray, np.ndarray, dict, dict]:
    xmin, ymin, xmax, ymax = grid_bounds(terrain)
    width, height = int(terrain["width"]), int(terrain["height"])
    xs = xmin + (np.arange(width) + 0.5) * (xmax - xmin) / width
    ys = ymax - (np.arange(height) + 0.5) * (ymax - ymin) / height
    xx, yy = np.meshgrid(xs, ys)
    local = (np.abs(xx - HOUSE_X) <= HOUSE_HALF_SIZE_M) & (np.abs(yy - HOUSE_Y) <= HOUSE_HALF_SIZE_M)
    east = xx > line_x_at_y(yy)
    local_bounds = (
        HOUSE_X - HOUSE_HALF_SIZE_M,
        HOUSE_Y - HOUSE_HALF_SIZE_M,
        HOUSE_X + HOUSE_HALF_SIZE_M,
        HOUSE_Y + HOUSE_HALF_SIZE_M,
    )
    to_utm = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    line_utm = [to_utm.transform(lon, lat) for lon, lat in SEASIDE_LINE]
    spec = {
        "crs": CRS,
        "house_patch": {"bounds": local_bounds, "resolution_m": 0.25, "label": "25 cm native LiDAR patch around 19 Island View Ave"},
        "east_of_seaside": {"resolution_m": 0.5, "label": "50 cm native LiDAR east of Seaside Avenue", "line": SEASIDE_LINE, "line_utm": line_utm},
        "fallback": {"resolution_m": 1.0, "label": "Existing 1 m terrain elsewhere"},
    }
    return local, east & ~local, spec, {"x": xs, "y": ys}


def load_base_polygons(path: Path, to_utm):
    data = json.loads(path.read_text())
    if data.get("type") != "FeatureCollection":
        raise ValueError(f"{path} is not GeoJSON")
    return [shapely_transform(to_utm, shape(feature["geometry"])) for feature in data["features"] if feature.get("geometry")]


def write_scenarios(
    app_dir: Path,
    terrain: dict,
    hybrid: np.ndarray,
    replacement_mask: np.ndarray,
    land_dir: Path,
) -> dict:
    xmin, ymin, xmax, ymax = grid_bounds(terrain)
    width, height = int(terrain["width"]), int(terrain["height"])
    res_x = (xmax - xmin) / width
    res_y = (ymax - ymin) / height
    transform = from_origin(xmin, ymax, res_x, res_y)
    to_utm = Transformer.from_crs("EPSG:4326", CRS, always_xy=True).transform
    from_utm = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True).transform
    to_utm = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    line = [to_utm.transform(lon, lat) for lon, lat in SEASIDE_LINE]
    east_poly = Polygon([(line[0][0], ymin), *line, (line[-1][0], ymax), (xmax, ymax), (xmax, ymin)])
    zone_geom = east_poly.union(box(HOUSE_X - HOUSE_HALF_SIZE_M, HOUSE_Y - HOUSE_HALF_SIZE_M,
                                    HOUSE_X + HOUSE_HALF_SIZE_M, HOUSE_Y + HOUSE_HALF_SIZE_M))
    if replacement_mask.sum() == 0:
        raise ValueError("hybrid replacement mask is empty")

    levels = range(528, 721, 2)
    counts = {}
    for tick in levels:
        source = land_dir / f"land-{tick}.geojson"
        if not source.exists():
            raise FileNotFoundError(source)
        original = unary_union(load_base_polygons(source, to_utm))
        retained = original.difference(zone_geom)
        threshold_cm = (tick / 48.0) * 30.48
        flooded = (hybrid <= threshold_cm) & (hybrid != -32768) & replacement_mask
        generated = []
        # Polygonize only the high-resolution replacement area.  The 1 m
        # output grid keeps the public static layers compact while the source
        # values still come from the 25/50 cm products.
        for geom, value in shapes(flooded.astype("uint8"), mask=replacement_mask, transform=transform):
            if value:
                generated.append(shape(geom))
        merged = retained
        if generated:
            merged = unary_union([retained, unary_union(generated)])
        features = []
        if not merged.is_empty:
            geoms = list(merged.geoms) if merged.geom_type == "MultiPolygon" else [merged]
            features = [{"type": "Feature", "properties": {"level_ft": tick / 48.0}, "geometry": mapping(shapely_transform(from_utm, g))} for g in geoms]
        out = {"type": "FeatureCollection", "features": features}
        (app_dir / source.name).write_text(json.dumps(out, separators=(",", ":")) + "\n")
        counts[str(tick)] = len(features)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-dir", type=Path, default=Path("."))
    parser.add_argument("--native-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("build/hybrid-inundation"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    terrain, base = parse_terrain((args.app_dir / "index.html").read_text())
    local_mask, east_mask, spec, axes = zone_masks(terrain)
    bounds = grid_bounds(terrain)
    shape_out = base.shape

    # Read the 50 cm surface at a 1 m output grid for scenario regeneration.
    east_1m = read_native(args.native_dir / "050cm/dem_050cm.cog.tif", bounds, shape_out)
    hybrid = base.copy()
    hybrid[east_mask] = east_1m[east_mask]

    # The small house patch is read at native 25 cm for the browser and
    # resampled to the 1 m scenario grid only for compact polygon generation.
    local_bounds = tuple(spec["house_patch"]["bounds"])
    local_h, local_w = int(round((local_bounds[3] - local_bounds[1]))), int(round((local_bounds[2] - local_bounds[0])))
    local_1m = read_native(args.native_dir / "025cm/dem_025cm.cog.tif", local_bounds, (local_h, local_w))
    lcol0 = max(0, int(math.floor((local_bounds[0] - bounds[0]) / ((bounds[2] - bounds[0]) / terrain["width"]))))
    lrow0 = max(0, int(math.floor((bounds[3] - local_bounds[3]) / ((bounds[3] - bounds[1]) / terrain["height"]))))
    lrow1 = min(base.shape[0], lrow0 + local_1m.shape[0])
    lcol1 = min(base.shape[1], lcol0 + local_1m.shape[1])
    hybrid[lrow0:lrow1, lcol0:lcol1] = local_1m[: lrow1 - lrow0, : lcol1 - lcol0]

    replacement = east_mask | local_mask
    (args.output_dir / "terrain-050cm-east.bin").parent.mkdir(parents=True, exist_ok=True)
    # Keep browser assets cropped to their service zones rather than shipping
    # another full-AOI raster.
    east_bounds = (max(bounds[0], 387850.0), bounds[1], bounds[2], bounds[3])
    # Read at exact native resolution for the browser assets.
    east_grid = read_native(args.native_dir / "050cm/dem_050cm.cog.tif", east_bounds,
                            (int(math.ceil((east_bounds[3] - east_bounds[1]) / 0.5)), int(math.ceil((east_bounds[2] - east_bounds[0]) / 0.5))))
    compress_grid(args.output_dir / "terrain-050cm-east.bin", east_grid)
    house_grid = read_native(args.native_dir / "025cm/dem_025cm.cog.tif", local_bounds,
                             (int(round((local_bounds[3] - local_bounds[1]) / 0.25)), int(round((local_bounds[2] - local_bounds[0]) / 0.25))))
    compress_grid(args.output_dir / "terrain-025cm-house.bin", house_grid)
    spec["house_patch"].update({"file": "terrain-025cm-house.bin", "width": int(house_grid.shape[1]), "height": int(house_grid.shape[0])})
    spec["east_of_seaside"].update({"file": "terrain-050cm-east.bin", "bounds": east_bounds, "width": int(east_grid.shape[1]), "height": int(east_grid.shape[0])})
    spec["base"] = {"bounds": bounds, "width": int(terrain["width"]), "height": int(terrain["height"]), "resolution_m": 1.0}
    (args.output_dir / "hybrid-terrain.json").write_text(json.dumps(spec, indent=2) + "\n")

    counts = write_scenarios(args.app_dir, terrain, hybrid, replacement, args.app_dir)
    manifest = {
        "schema_version": 1,
        "surface_policy": "25 cm around 19 Island View Ave; 50 cm east of Seaside Avenue; 1 m elsewhere",
        "scenario_surface": "All land-*.geojson layers regenerated from the hybrid surface",
        "native_source": "NOAA NGS Topobathy LiDAR Coastal Maine 10423",
        "crs": CRS,
        "scenario_feature_counts": counts,
        "browser_assets": ["terrain-025cm-house.bin", "terrain-050cm-east.bin", "hybrid-terrain.json"],
    }
    (args.output_dir / "hybrid-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
