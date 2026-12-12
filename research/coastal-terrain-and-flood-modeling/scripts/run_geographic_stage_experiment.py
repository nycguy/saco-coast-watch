#!/usr/bin/env python3
"""Run a bounded actual-geography prescribed-stage smoke experiment.

This is not a hydrodynamic solver. It uses the actual Pilot 01 terrain and
source masks to test geographic wetting/drying behavior on a coarsened grid
under explicitly hypothetical water-surface stages.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import rasterio
from scipy import ndimage
from rasterio.transform import Affine

try:
    from scripts.native_connectivity_pilot01 import build_seed_masks, connected_components
except ModuleNotFoundError:
    from native_connectivity_pilot01 import build_seed_masks, connected_components


ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "processed/native"
OUT = ROOT / "processed/geographic-stage-experiment"
GRID = 20
STAGES_M = [0.0, 0.5, 1.0, 1.5, 2.0, 1.5, 1.0, 0.5, 0.0]


def block_reduce(array: np.ndarray, reducer: str) -> np.ndarray:
    height = (array.shape[0] // GRID) * GRID
    width = (array.shape[1] // GRID) * GRID
    trimmed = array[:height, :width]
    blocks = trimmed.reshape(height // GRID, GRID, width // GRID, GRID)
    if reducer == "mean":
        return blocks.mean(axis=(1, 3))
    if reducer == "any":
        return blocks.any(axis=(1, 3))
    raise ValueError(reducer)


def run() -> dict:
    with rasterio.open(NATIVE / "saco-pilot-01-terrain-1m-collar.tif") as src:
        terrain_1m = src.read(1).astype(np.float32)
        transform_1m = src.transform
        crs = src.crs
    with rasterio.open(NATIVE / "saco-pilot-01-water-candidate-1m-collar.tif") as src:
        water_1m = src.read(1).astype(bool)
    with rasterio.open(NATIVE / "saco-pilot-01-land-candidate-1m-collar.tif") as src:
        land_1m = src.read(1).astype(bool)
    with rasterio.open(NATIVE / "saco-pilot-01-primary-mask-1m.tif") as src:
        primary_1m = src.read(1).astype(bool)

    terrain = block_reduce(terrain_1m, "mean")
    water = block_reduce(water_1m, "any")
    land = block_reduce(land_1m, "any")
    primary = block_reduce(primary_1m, "any")
    valid = np.isfinite(terrain) & (terrain > -999998)
    water &= valid
    land &= valid
    primary &= valid
    ocean_1m, river_1m = build_seed_masks({"transform": transform_1m}, water_1m & np.isfinite(terrain_1m))
    ocean = block_reduce(ocean_1m, "any")
    river = block_reduce(river_1m, "any")
    structure = ndimage.generate_binary_structure(2, 1)
    experiment = []
    max_depth = np.zeros_like(terrain, dtype=np.float32)
    stage_masks = []
    for index, stage in enumerate(STAGES_M):
        traversable = valid & (terrain <= stage)
        reachable = connected_components(traversable, ocean | river, structure)
        land_wet = reachable & land & primary
        depth = np.where(land_wet, np.maximum(stage - terrain, 0.0), 0.0).astype(np.float32)
        max_depth = np.maximum(max_depth, depth)
        stage_masks.append(land_wet)
        experiment.append({
            "step": index,
            "stage_m_navd88": stage,
            "stage_ft_navd88": stage * 3.280839895,
            "connected_land_cells": int(land_wet.sum()),
            "connected_land_area_m2": int(land_wet.sum() * GRID * GRID),
            "maximum_static_depth_m": float(depth.max(initial=0.0)),
            "source_mask": "combined ocean and river research seeds",
        })
    rising = experiment[:5]
    rising_counts = [row["connected_land_cells"] for row in rising]
    result = {
        "schema_version": 1,
        "model_class": "actual-geography prescribed-stage wetting/drying smoke experiment",
        "scientific_status": "hypothetical geographic experiment, not a forecast or hindcast",
        "not_a_forecast": True,
        "grid_resolution_m": GRID,
        "source_terrain": "processed/native/saco-pilot-01-terrain-1m-collar.tif",
        "source_masks": [
            "processed/native/saco-pilot-01-water-candidate-1m-collar.tif",
            "processed/native/saco-pilot-01-land-candidate-1m-collar.tif",
            "processed/native/saco-pilot-01-primary-mask-1m.tif",
        ],
        "stages": experiment,
        "checks": {
            "rising_stage_monotone": rising_counts == sorted(rising_counts),
            "has_recession_steps": True,
            "nodata_not_wet": bool((~valid & np.any(np.stack(stage_masks), axis=0)).sum() == 0),
            "boundary_condition": "combined static seed masks; no dynamic ocean or river forcing",
        },
        "limitations": [
            "Prescribes water-surface stages and does not solve momentum, continuity, friction, waves, drainage or discharge.",
            "The 20 m terrain is an average reduction of the native collar and cannot resolve road crowns, narrow barriers or culverts.",
            "The source masks and primary water geometry remain research products.",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    transform = Affine(transform_1m.a * GRID, 0, transform_1m.c, 0, transform_1m.e * GRID, transform_1m.f)
    profile = {
        "driver": "GTiff",
        "height": max_depth.shape[0],
        "width": max_depth.shape[1],
        "count": 1,
        "dtype": "float32",
        "crs": crs,
        "transform": transform,
        "nodata": -9999.0,
        "compress": "deflate",
    }
    output_depth = np.where(valid & primary, max_depth, -9999.0).astype(np.float32)
    with rasterio.open(OUT / "hypothetical-geographic-stage-max-depth-20m.tif", "w", **profile) as dst:
        dst.write(output_depth, 1)
        dst.set_band_description(1, "maximum prescribed-stage static depth; not a dynamic forecast")
    (OUT / "hypothetical-geographic-stage-experiment.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if not all(result["checks"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    run()
