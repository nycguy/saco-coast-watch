#!/usr/bin/env python3
"""Run source-separated native-grid static connectivity for Saco Pilot 01."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.enums import Resampling
from scipy import ndimage
from shapely.geometry import shape

try:
    from scripts.build_saco_pilot_aoi import coastline_lines
except ModuleNotFoundError:
    from build_saco_pilot_aoi import coastline_lines


ROOT = Path(__file__).resolve().parents[1]
TERRAIN = ROOT / "processed" / "native" / "saco-pilot-01-terrain-1m-collar.tif"
WATER = ROOT / "processed" / "native" / "saco-pilot-01-water-candidate-1m-collar.tif"
LAND = ROOT / "processed" / "native" / "saco-pilot-01-land-candidate-1m-collar.tif"
PRIMARY = ROOT / "processed" / "native" / "saco-pilot-01-primary-mask-1m.tif"
OUT = ROOT / "processed" / "connectivity-pilot01"
ROAD_SUMMARY = ROOT / "processed" / "roads" / "road-profiles-pilot01-native-1m-summary.json"
ROAD_LOW_POINTS = ROOT / "processed" / "roads" / "road-low-points-pilot01-native-1m.geojson"
NODATA_FLOAT = -999999.0
NODATA_MASK = 255
SIX_INCH_M = 0.1524
SCENARIO_LEVELS = tuple(round(i * SIX_INCH_M, 4) for i in range(15))


def write_mask(path: Path, array: np.ndarray, profile: dict) -> None:
    with rasterio.open(path, "w", driver="GTiff", height=array.shape[0], width=array.shape[1], count=1, dtype="uint8", crs=profile["crs"], transform=profile["transform"], nodata=NODATA_MASK, compress="deflate", tiled=True, blockxsize=256, blockysize=256) as dst:
        dst.write(np.where(profile["primary"], np.where(array, 1, 0), NODATA_MASK).astype("uint8"), 1)


def write_depth(path: Path, depth: np.ndarray, profile: dict) -> None:
    with rasterio.open(path, "w", driver="GTiff", height=depth.shape[0], width=depth.shape[1], count=1, dtype="float32", crs=profile["crs"], transform=profile["transform"], nodata=NODATA_FLOAT, compress="deflate", predictor=3, tiled=True, blockxsize=256, blockysize=256) as dst:
        dst.write(depth.astype("float32"), 1)


def connected_components(traversable: np.ndarray, seed: np.ndarray, structure: np.ndarray) -> np.ndarray:
    labels, _ = ndimage.label(traversable, structure=structure)
    seed_labels = np.unique(labels[seed & traversable])
    seed_labels = seed_labels[seed_labels != 0]
    if seed_labels.size == 0:
        return np.zeros_like(traversable, dtype=bool)
    return np.isin(labels, seed_labels)


def build_seed_masks(profile: dict, water_candidate: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ocean_line, river_line = coastline_lines()
    ocean_corridor = rasterize([(ocean_line.buffer(650), 1)], out_shape=water_candidate.shape, transform=profile["transform"], fill=0, dtype="uint8").astype(bool)
    river_corridor = rasterize([(river_line.buffer(500), 1)], out_shape=water_candidate.shape, transform=profile["transform"], fill=0, dtype="uint8").astype(bool)
    ocean = water_candidate & ocean_corridor
    river = water_candidate & river_corridor & ~ocean
    return ocean, river


def resolution_case(elevation: np.ndarray, water: np.ndarray, land: np.ndarray, primary: np.ndarray, level: float, structure: np.ndarray) -> tuple[float, int, int]:
    valid = np.isfinite(elevation)
    traversable = valid & (elevation <= level)
    ocean = connected_components(traversable, water, structure)
    land_connected = ocean & land & primary
    disconnected = valid & (elevation <= level) & ~ocean & land & primary
    return float(land_connected.sum()), int(disconnected.sum()), int(ocean.sum())


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    with rasterio.open(TERRAIN) as terrain_src, rasterio.open(WATER) as water_src, rasterio.open(LAND) as land_src, rasterio.open(PRIMARY) as primary_src:
        elevation = terrain_src.read(1).astype(np.float32)
        water_candidate = water_src.read(1).astype(bool)
        land_candidate = land_src.read(1).astype(bool)
        primary = primary_src.read(1).astype(bool)
        profile = {"crs": terrain_src.crs, "transform": terrain_src.transform, "primary": primary}
    valid = np.isfinite(elevation) & (elevation > -999998)
    water_candidate &= valid
    land_candidate &= valid
    ocean_seed, river_seed = build_seed_masks(profile, water_candidate)
    combined_seed = ocean_seed | river_seed
    structures = {"4": ndimage.generate_binary_structure(2, 1), "8": ndimage.generate_binary_structure(2, 2)}
    structure = structures["4"]
    first_ocean = np.full(elevation.shape, 65535, dtype=np.uint16)
    first_river = np.full(elevation.shape, 65535, dtype=np.uint16)
    first_combined = np.full(elevation.shape, 65535, dtype=np.uint16)
    rows = []
    for index, level in enumerate(SCENARIO_LEVELS):
        traversable = valid & (elevation <= level)
        ocean = connected_components(traversable, ocean_seed, structure)
        river = connected_components(traversable, river_seed, structure)
        combined = connected_components(traversable, combined_seed, structure)
        first_ocean[(first_ocean == 65535) & ocean] = index
        first_river[(first_river == 65535) & river] = index
        first_combined[(first_combined == 65535) & combined] = index
        connected_land = combined & land_candidate & primary
        disconnected_land = traversable & land_candidate & primary & ~combined
        depth = np.full(elevation.shape, NODATA_FLOAT, dtype=np.float32)
        depth[land_candidate & primary] = np.where(combined[land_candidate & primary], np.maximum(0.0, level - elevation[land_candidate & primary]), 0.0)
        prefix = f"scenario_{index:02d}_{int(round(level / SIX_INCH_M)):02d}half_ft_{level:.4f}m"
        write_mask(OUT / f"ocean-connected-{prefix}.tif", ocean, profile)
        write_mask(OUT / f"river-connected-{prefix}.tif", river, profile)
        write_mask(OUT / f"combined-connected-{prefix}.tif", combined, profile)
        write_mask(OUT / f"disconnected-land-{prefix}.tif", disconnected_land, profile)
        write_depth(OUT / f"combined-land-depth-{prefix}.tif", depth, profile)
        rows.append({
            "scenario_index": index,
            "water_level_m_navd88": level,
            "water_level_ft_navd88": level * 3.280839895,
            "six_inch_increment": index,
            "ocean_seed_cells": int(ocean_seed.sum()),
            "river_seed_cells": int(river_seed.sum()),
            "ocean_connected_land_cells": int((ocean & land_candidate & primary).sum()),
            "river_connected_land_cells": int((river & land_candidate & primary).sum()),
            "combined_connected_land_cells": int(connected_land.sum()),
            "disconnected_low_land_cells": int(disconnected_land.sum()),
            "combined_connected_land_area_m2_at_1m": int(connected_land.sum()),
            "disconnected_low_land_area_m2_at_1m": int(disconnected_land.sum()),
            "interpretation": "hypothetical static NAVD88 terrain connectivity; not a forecast or closure determination",
        })

    for label, array in [("ocean", first_ocean), ("river", first_river), ("combined", first_combined)]:
        out = np.where(primary & valid, array, 65535).astype(np.uint16)
        with rasterio.open(OUT / f"first-connected-{label}-six-inch-index.tif", "w", driver="GTiff", height=out.shape[0], width=out.shape[1], count=1, dtype="uint16", crs=profile["crs"], transform=profile["transform"], nodata=65535, compress="deflate", tiled=True, blockxsize=256, blockysize=256) as dst:
            dst.write(out, 1)

    (OUT / "scenario-summary-six-inch.json").write_text(json.dumps({"schema_version": 1, "increment_m": SIX_INCH_M, "levels": rows}, indent=2) + "\n")
    with (OUT / "scenario-summary-six-inch.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    sensitivity = []
    with rasterio.open(TERRAIN) as source:
        for factor in (1, 5, 10, 20):
            if factor == 1:
                e, w, l, p = elevation, water_candidate, land_candidate, primary
            else:
                h = max(1, source.height // factor)
                wid = max(1, source.width // factor)
                # Average resampling is used for the sensitivity surface; the
                # native 1 m products remain the authoritative low-point view.
                e = source.read(1, out_shape=(h, wid), resampling=Resampling.average).astype(np.float32)
                with rasterio.open(WATER) as ws, rasterio.open(LAND) as ls, rasterio.open(PRIMARY) as ps:
                    w = ws.read(1, out_shape=(h, wid), resampling=Resampling.average) > 0
                    l = ls.read(1, out_shape=(h, wid), resampling=Resampling.average) > 0
                    p = ps.read(1, out_shape=(h, wid), resampling=Resampling.average) > 0
            land_area, disconnected_area, connected_cells = resolution_case(np.where(e > -999998, e, np.nan), w, l, p, 1.0, structure)
            sensitivity.append({"grid_resolution_m": factor, "water_level_m_navd88": 1.0, "connected_land_cells": int(land_area), "disconnected_low_land_cells": disconnected_area, "connected_total_cells": connected_cells})
    with (OUT / "resolution-sensitivity-1m-5m-10m-20m.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=sensitivity[0].keys())
        writer.writeheader()
        writer.writerows(sensitivity)

    low_points = json.loads(ROAD_LOW_POINTS.read_text())["features"]
    road_summary = json.loads(ROAD_SUMMARY.read_text())
    summary = {
        "schema_version": 1,
        "grid": {"resolution_m": 1, "connectivity": "4-neighbor", "bounds": "native terrain collar; results clipped to primary AOI"},
        "seed_masks": {"ocean_cells": int(ocean_seed.sum()), "river_cells": int(river_seed.sum()), "combined_cells": int(combined_seed.sum())},
        "scenario_count": len(rows),
        "scenario_increment_m": SIX_INCH_M,
        "primary_aoi_area_m2": int(primary.sum()),
        "road_profile_count": road_summary["profile_feature_count"],
        "road_low_point_count": len(low_points),
        "caveats": [
            "ocean and river seeds use audited shoreline corridors intersected with NOAA <=0 m candidate water cells",
            "static connectivity excludes wave runup, overtopping, drainage operation, culverts, rainfall and river discharge",
            "false and NoData are distinct in published masks: 0 is valid negative, 1 is connected/positive, 255 is outside the primary AOI",
            "six-inch scenarios are water-level increments, not six-inch terrain accuracy",
        ],
    }
    (OUT / "connectivity-pilot01-metadata.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
