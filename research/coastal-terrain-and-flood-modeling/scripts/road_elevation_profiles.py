#!/usr/bin/env python3
"""Sample public road centerlines against acquired terrain."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
import rasterio
from shapely.geometry import LineString, shape


ROOT = Path(__file__).resolve().parents[1]
ROADS = ROOT / "original/roads/maine-e911-focus-roads.geojson"
RASTER = ROOT / "original/maine-dem/USGS_1M_SacoBay_2020_A20_crop.tif"
OUT = ROOT / "processed/roads"


def sample_line(line: LineString, interval: float = 10.0) -> list[tuple[float, float]]:
    count = max(2, int(math.ceil(line.length / interval)) + 1)
    distances = np.linspace(0.0, line.length, count)
    return [(line.interpolate(float(distance)).x, line.interpolate(float(distance)).y) for distance in distances]


def local_minima(values: list[float | None], neighborhood: int = 2) -> list[int]:
    result = []
    for index, value in enumerate(values):
        if value is None:
            continue
        start = max(0, index - neighborhood)
        end = min(len(values), index + neighborhood + 1)
        window = [item for item in values[start:end] if item is not None]
        if len(window) >= 3 and value == min(window) and window.count(value) == 1:
            result.append(index)
    return result


def run() -> dict[str, object]:
    OUT.mkdir(parents=True, exist_ok=True)
    roads = json.loads(ROADS.read_text(encoding="utf-8"))
    profiles: list[dict[str, object]] = []
    with rasterio.open(RASTER) as source:
        for feature in roads.get("features", []):
            geometry = shape(feature["geometry"])
            if geometry.geom_type != "LineString" or geometry.length < 50:
                continue
            points = sample_line(geometry)
            samples = list(source.sample(points, masked=True))
            values: list[float | None] = []
            for sample in samples:
                value = sample[0]
                values.append(None if np.ma.is_masked(value) or not np.isfinite(value) else float(value))
            valid = [value for value in values if value is not None]
            if len(valid) < 3:
                continue
            minima = local_minima(values)
            props = feature.get("properties", {})
            profiles.append({
                "objectid": props.get("OBJECTID"),
                "road_name": props.get("ST_FULLNAME") or props.get("STREETNAME") or props.get("RDNAME"),
                "town": props.get("TOWN"),
                "profile_spacing_m": 10,
                "sample_count": len(values),
                "valid_sample_count": len(valid),
                "minimum_elevation_m_navd88": min(valid),
                "maximum_elevation_m_navd88": max(valid),
                "elevation_range_m": max(valid) - min(valid),
                "local_minimum_sample_indices": minima,
                "source": "USGS 1 m South Coastal Maine 2020 DEM; public Maine E911 road centerlines",
                "interpretation": "terrain sample only; not a road-surface survey or closure prediction",
            })
    profiles.sort(key=lambda item: (str(item["road_name"]), str(item["objectid"])))
    (OUT / "road_elevation_profiles.json").write_text(json.dumps({"schema_version": 1, "profiles": profiles}, indent=2) + "\n", encoding="utf-8")
    with (OUT / "road_elevation_profiles.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "objectid", "road_name", "town", "profile_spacing_m", "sample_count", "valid_sample_count",
            "minimum_elevation_m_navd88", "maximum_elevation_m_navd88", "elevation_range_m", "local_minimum_sample_indices",
        ])
        writer.writeheader()
        for profile in profiles:
            row = {key: profile[key] for key in writer.fieldnames}
            row["local_minimum_sample_indices"] = json.dumps(row["local_minimum_sample_indices"])
            writer.writerow(row)
    return {"profile_count": len(profiles), "outputs": [str(OUT / "road_elevation_profiles.json"), str(OUT / "road_elevation_profiles.csv")]}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
