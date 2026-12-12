#!/usr/bin/env python3
"""Generate native 1 m public-road terrain profiles for Saco Pilot 01."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
import rasterio
from shapely.geometry import LineString, MultiLineString, Point, mapping, shape


ROOT = Path(__file__).resolve().parents[1]
ROADS = ROOT / "original" / "saco-pilot-01-roads.geojson"
AOI = ROOT / "processed" / "aoi" / "saco-pilot-01-primary-aoi.geojson"
RASTER = ROOT / "processed" / "native" / "saco-pilot-01-terrain-1m-collar.tif"
OUT = ROOT / "processed" / "roads"


def local_minima(values: list[float], radius: int = 5) -> list[int]:
    result = []
    for i, value in enumerate(values):
        lo = max(0, i - radius)
        hi = min(len(values), i + radius + 1)
        window = values[lo:hi]
        if len(window) >= 3 and value == min(window) and window.count(value) == 1:
            result.append(i)
    return result


def lines_from_geometry(geometry):
    if geometry.geom_type == "LineString":
        return [geometry]
    if geometry.geom_type == "MultiLineString":
        return list(geometry.geoms)
    return []


def sample_line(line: LineString, interval_m: float = 1.0) -> list[tuple[float, float]]:
    count = max(2, int(math.ceil(line.length / interval_m)) + 1)
    distances = np.linspace(0.0, line.length, count)
    return [(line.interpolate(float(distance)).x, line.interpolate(float(distance)).y) for distance in distances]


def feature_record(geometry: LineString, props: dict, source) -> tuple[dict, list[dict]] | None:
    points = sample_line(geometry)
    distances = np.linspace(0.0, geometry.length, len(points))
    values = []
    for result in source.sample(points, masked=True):
        value = result[0]
        values.append(None if np.ma.is_masked(value) or not np.isfinite(value) or value <= -999998 else float(value))
    valid_pairs = [(point, distance, value) for point, distance, value in zip(points, distances, values) if value is not None]
    if len(valid_pairs) < 3:
        return None
    valid_points = [pair[0] for pair in valid_pairs]
    valid_distances = [pair[1] for pair in valid_pairs]
    valid_values = [pair[2] for pair in valid_pairs]
    low_indices = local_minima(valid_values)
    low_features = []
    for index in low_indices:
        x, y = valid_points[index]
        low_features.append({
            "type": "Feature",
            "geometry": mapping(Point(x, y)),
            "properties": {
                "road_name": props.get("ST_FULLNAME"),
                "town": props.get("TOWN"),
                "objectid": props.get("OBJECTID"),
                "elevation_m_navd88": valid_values[index],
                "sample_spacing_m": 1,
                "interpretation": "local terrain minimum along public centerline; not a pavement or closure survey",
            },
        })
    record = {
        "objectid": props.get("OBJECTID"),
        "road_name": props.get("ST_FULLNAME"),
        "town": props.get("TOWN"),
        "length_m_inside_primary_aoi": geometry.length,
        "sample_spacing_m": 1,
        "sample_count": len(points),
        "valid_sample_count": len(valid_values),
        "minimum_elevation_m_navd88": min(valid_values),
        "maximum_elevation_m_navd88": max(valid_values),
        "mean_elevation_m_navd88": float(np.mean(valid_values)),
        "elevation_range_m": max(valid_values) - min(valid_values),
        "local_minimum_count": len(low_features),
        "profile": [
            {"distance_m": float(distance), "elevation_m_navd88": float(value)}
            for distance, value in zip(valid_distances, valid_values)
        ],
        "source": "Maine E911 road centerline + USGS 2020 / NOAA 2022-2023 native 1 m terrain",
        "interpretation": "centerline terrain profile; road crown, pavement, curb and driveway elevation remain unresolved",
    }
    return record, low_features


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    roads = json.loads(ROADS.read_text())
    primary = shape(json.loads(AOI.read_text())["features"][0]["geometry"])
    profiles = []
    low_points = []
    with rasterio.open(RASTER) as source:
        for feature in roads["features"]:
            geometry = shape(feature["geometry"]).intersection(primary)
            for line in lines_from_geometry(geometry):
                if line.length < 3:
                    continue
                result = feature_record(line, feature["properties"], source)
                if result is not None:
                    profile, minima = result
                    profiles.append(profile)
                    low_points.extend(minima)
    profiles.sort(key=lambda row: (row["road_name"] or "", row["objectid"] or 0))
    (OUT / "road-profiles-pilot01-native-1m.json").write_text(json.dumps({"schema_version": 1, "profiles": profiles}, indent=2) + "\n")
    with (OUT / "road-profiles-pilot01-native-1m.csv").open("w", newline="") as stream:
        fields = list(profiles[0]) if profiles else []
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(profiles)
    (OUT / "road-low-points-pilot01-native-1m.geojson").write_text(json.dumps({
        "type": "FeatureCollection",
        "name": "Saco Pilot 01 public-road terrain low points",
        "crs": {"type": "name", "properties": {"name": "EPSG:26919"}},
        "features": low_points,
    }, indent=2) + "\n")
    summary = {
        "schema_version": 1,
        "profile_feature_count": len(profiles),
        "unique_road_names": len({row["road_name"] for row in profiles}),
        "public_road_length_m_inside_primary_aoi": sum(row["length_m_inside_primary_aoi"] for row in profiles),
        "local_low_point_count": len(low_points),
        "minimum_profile_elevation_m_navd88": min((row["minimum_elevation_m_navd88"] for row in profiles), default=None),
        "source": "Maine E911 road centerlines intersected with the authoritative Saco Pilot 01 primary AOI",
        "limitation": "multiple centerline segments may represent the same named road; profile output is not a road-surface or access-closure determination",
    }
    (OUT / "road-profiles-pilot01-native-1m-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
