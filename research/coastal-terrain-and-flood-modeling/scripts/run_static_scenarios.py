#!/usr/bin/env python3
"""Run bounded static coastal-connectivity scenarios over acquired terrain."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import rasterio

try:
    from .connectivity import connected_inundation, disconnected_low_areas, minimax_connection_threshold
except ImportError:
    from connectivity import connected_inundation, disconnected_low_areas, minimax_connection_threshold


ROOT = Path(__file__).resolve().parents[1]
TERRAIN = ROOT / "processed/terrain/terrain_10m_connectivity_surface.tif"
SOURCE = ROOT / "processed/terrain/terrain_source_10m.tif"
OUT = ROOT / "processed/scenarios"
SCENARIOS = (0.0, 0.5, 1.0, 1.5, 2.0)


def write_raster(path: Path, array: np.ndarray, profile: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=array.shape[0],
        width=array.shape[1],
        count=1,
        dtype="uint8" if array.dtype == bool else "float32",
        crs=profile["crs"],
        transform=profile["transform"],
        nodata=0 if array.dtype == bool else -999999.0,
        compress="deflate",
        predictor=2 if array.dtype == bool else 3,
        tiled=True,
        blockxsize=256,
        blockysize=256,
    ) as destination:
        if array.dtype == bool:
            destination.write(array.astype(np.uint8), 1)
        else:
            destination.write(np.where(np.isfinite(array), array, -999999.0).astype("float32"), 1)


def run() -> dict[str, object]:
    OUT.mkdir(parents=True, exist_ok=True)
    with rasterio.open(TERRAIN) as terrain_source, rasterio.open(SOURCE) as source_source:
        elevation = terrain_source.read(1).astype(float)
        source_code = source_source.read(1)
        profile = {"crs": terrain_source.crs, "transform": terrain_source.transform}
    valid = elevation > -999998
    land_mask = valid & (source_code == 1)
    # A source-qualified seed is used only where the NOAA topobathy surface is
    # below -1 m NAVD88. This is a bounded water-source heuristic, not a
    # shoreline classification or a tidal datum conversion.
    seed = valid & (source_code == 2) & (elevation <= -1.0)
    threshold = minimax_connection_threshold(np.where(valid, elevation, np.nan), seed, connectivity=4)
    threshold[~valid] = np.nan
    write_raster(OUT / "connected_inundation_threshold_m_navd88.tif", threshold, profile)
    rows = []
    for level in SCENARIOS:
        connected = connected_inundation(np.where(valid, elevation, np.nan), level, seed, connectivity=4)
        disconnected = disconnected_low_areas(np.where(valid, elevation, np.nan), level, connected)
        connected_land = connected & land_mask
        disconnected_land = disconnected & land_mask
        depth = np.where(connected_land, np.maximum(0.0, level - elevation), np.nan)
        write_raster(OUT / f"connected_{level:.1f}m_navd88.tif", connected, profile)
        write_raster(OUT / f"disconnected_{level:.1f}m_navd88.tif", disconnected, profile)
        write_raster(OUT / f"depth_{level:.1f}m_navd88.tif", depth, profile)
        rows.append({
            "water_level_m_navd88": level,
            "seed_cell_count": int(seed.sum()),
            "connected_cell_count": int(connected.sum()),
            "disconnected_low_cell_count": int(disconnected.sum()),
            "connected_area_km2_at_10m_grid": float(connected.sum() * 100 / 1_000_000),
            "connected_land_cell_count": int(connected_land.sum()),
            "disconnected_low_land_cell_count": int(disconnected_land.sum()),
            "connected_land_area_km2_at_10m_grid": float(connected_land.sum() * 100 / 1_000_000),
            "maximum_static_land_depth_m": float(np.nanmax(depth)) if connected_land.any() else None,
            "interpretation": "hypothetical static connected terrain result; not a dynamic forecast or confirmed road/property flooding",
        })
    (OUT / "scenario-summary.json").write_text(json.dumps({"schema_version": 1, "scenarios": rows}, indent=2) + "\n", encoding="utf-8")
    with (OUT / "scenario-summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return {"seed_cells": int(seed.sum()), "scenarios": rows}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
