#!/usr/bin/env python3
"""Independently reproduce and audit the Phase II native connectivity outputs."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.transform import rowcol
from scipy import ndimage
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

try:
    from scripts.native_connectivity_pilot01 import build_seed_masks, connected_components, SCENARIO_LEVELS
except ModuleNotFoundError:
    from native_connectivity_pilot01 import build_seed_masks, connected_components, SCENARIO_LEVELS


ROOT = Path(__file__).resolve().parents[1]
TERRAIN = ROOT / "processed/native/saco-pilot-01-terrain-1m-collar.tif"
WATER = ROOT / "processed/native/saco-pilot-01-water-candidate-1m-collar.tif"
LAND = ROOT / "processed/native/saco-pilot-01-land-candidate-1m-collar.tif"
PRIMARY = ROOT / "processed/native/saco-pilot-01-primary-mask-1m.tif"
LOW_POINTS = ROOT / "processed/roads/road-low-points-pilot01-native-1m.geojson"
AOI = ROOT / "processed/aoi/saco-pilot-01-land-exposure-area.geojson"
OUT = ROOT / "processed/connectivity-pilot01"


def component_stats(mask: np.ndarray, transform, structure) -> tuple[int, int, list[float] | None]:
    labels, count = ndimage.label(mask, structure=structure)
    if count == 0:
        return 0, 0, None
    sizes = np.bincount(labels.ravel())[1:]
    largest = int(sizes.max())
    label = int(np.argmax(sizes)) + 1
    rows, cols = np.where(labels == label)
    xs = []
    ys = []
    for row, col in zip(rows, cols):
        x, y = transform * (int(col), int(row))
        xs.append(x)
        ys.append(y)
    return int(count), largest, [min(xs), min(ys), max(xs), max(ys)]


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    with rasterio.open(TERRAIN) as src:
        elevation = src.read(1).astype(np.float32)
        transform = src.transform
        profile = {"crs": str(src.crs), "transform": transform, "height": src.height, "width": src.width}
    with rasterio.open(WATER) as src:
        water_candidate = src.read(1).astype(bool)
    with rasterio.open(LAND) as src:
        land_candidate = src.read(1).astype(bool)
    with rasterio.open(PRIMARY) as src:
        primary = src.read(1).astype(bool)
    valid = np.isfinite(elevation) & (elevation > -999998)
    water_candidate &= valid
    land_candidate &= valid
    ocean_seed, river_seed = build_seed_masks({"transform": transform}, water_candidate)
    structure = ndimage.generate_binary_structure(2, 1)
    low_points = json.loads(LOW_POINTS.read_text()).get("features", [])
    rows = []
    previous_combined = np.zeros_like(valid, dtype=bool)
    first_combined = np.full(elevation.shape, 65535, dtype=np.uint16)
    transition_features = []
    for index, level in enumerate(SCENARIO_LEVELS):
        traversable = valid & (elevation <= level)
        ocean = connected_components(traversable, ocean_seed, structure)
        river = connected_components(traversable, river_seed, structure)
        combined = connected_components(traversable, ocean_seed | river_seed, structure)
        first_combined[(first_combined == 65535) & combined] = index
        ocean_land = ocean & land_candidate & primary
        river_land = river & land_candidate & primary
        combined_land = combined & land_candidate & primary
        newly_connected = combined_land & ~previous_combined
        component_count, largest_component, component_bounds = component_stats(newly_connected, transform, structure)
        both_source = ocean_land & river_land
        rows.append({
            "scenario_index": index,
            "water_level_ft_navd88": level * 3.280839895,
            "water_level_m_navd88": level,
            "ocean_connected_land_cells": int(ocean_land.sum()),
            "river_connected_land_cells": int(river_land.sum()),
            "combined_connected_land_cells": int(combined_land.sum()),
            "new_combined_land_cells": int(newly_connected.sum()),
            "disconnected_low_land_cells": int((traversable & land_candidate & primary & ~combined).sum()),
            "ocean_river_overlap_land_cells": int(both_source.sum()),
            "ocean_equals_river_land": bool(np.array_equal(ocean_land, river_land)),
            "new_component_count": component_count,
            "largest_new_component_cells": largest_component,
            "largest_new_component_bounds_m": component_bounds,
        })
        if index in (8, 9, 10, 11):
            transition = newly_connected
            for geometry, value in shapes(transition.astype("uint8"), mask=transition, transform=transform):
                transition_features.append({
                    "type": "Feature",
                    "geometry": geometry,
                    "properties": {"scenario_index": index, "water_level_ft_navd88": level * 3.280839895, "interpretation": "newly connected land cells relative to prior six-inch scenario"},
                })
        previous_combined = combined_land

    monotonic_combined = all(rows[i]["combined_connected_land_cells"] <= rows[i + 1]["combined_connected_land_cells"] for i in range(len(rows) - 1))
    monotonic_ocean = all(rows[i]["ocean_connected_land_cells"] <= rows[i + 1]["ocean_connected_land_cells"] for i in range(len(rows) - 1))
    monotonic_river = all(rows[i]["river_connected_land_cells"] <= rows[i + 1]["river_connected_land_cells"] for i in range(len(rows) - 1))
    road_thresholds = []
    for item in low_points:
        x, y = item["geometry"]["coordinates"]
        row, col = rowcol(transform, x, y)
        index = int(first_combined[row, col]) if 0 <= row < first_combined.shape[0] and 0 <= col < first_combined.shape[1] else 65535
        road_thresholds.append({"road_name": item["properties"].get("road_name"), "elevation_m_navd88": item["properties"].get("elevation_m_navd88"), "first_combined_scenario_index": None if index == 65535 else index, "first_combined_ft_navd88": None if index == 65535 else index * 0.5})
    output = {
        "schema_version": 1,
        "source_products": [str(path.relative_to(ROOT)) for path in (TERRAIN, WATER, LAND, PRIMARY, LOW_POINTS)],
        "seed_cells": {"ocean": int(ocean_seed.sum()), "river": int(river_seed.sum()), "overlap": int((ocean_seed & river_seed).sum())},
        "reproduction": {"levels": rows, "monotonic_combined": monotonic_combined, "monotonic_ocean": monotonic_ocean, "monotonic_river": monotonic_river},
        "source_convergence_interpretation": "At higher levels ocean and river land masks may become identical because the same traversable terrain component is reachable from both seed families; this is connectivity convergence, not independent forcing attribution.",
        "road_low_point_thresholds": road_thresholds,
        "limitations": ["Static source connectivity does not establish flow direction, arrival time, discharge contribution, wave runup, overtopping, drainage operation or closure.", "Seed masks remain shoreline-corridor research masks and require an audited hydrographic and infrastructure network before operational use."],
    }
    (OUT / "independent-connectivity-review.json").write_text(json.dumps(output, indent=2) + "\n")
    with (OUT / "independent-connectivity-review.csv").open("w", newline="") as stream:
        fields = [key for key in rows[0] if key != "largest_new_component_bounds_m"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({key: row[key] for key in fields} for row in rows)
    (OUT / "connectivity-transition-4-to-5ft.geojson").write_text(json.dumps({"type": "FeatureCollection", "name": "Pilot 01 newly connected transition areas at 4 to 5 ft NAVD88", "crs": {"type": "name", "properties": {"name": profile["crs"]}}, "features": transition_features}, indent=2) + "\n")
    return output


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
