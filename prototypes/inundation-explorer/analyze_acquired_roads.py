#!/usr/bin/env python3
"""Sample acquired 1 m terrain along public E911 road geometry.

The result is deliberately labeled bare-earth terrain evidence. It does not
turn a DEM sample into a pavement, curb, gutter or drainage survey.
"""

import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np


TARGETS = {"Island View Avenue", "Island View Street", "Camp Ellis Avenue", "Eagle Avenue", "Surf Street"}


def read_dem(path):
    info = json.loads(subprocess.check_output(["gdalinfo", "-json", str(path)], text=True))
    width, height = info["size"]
    band = info["bands"][0]
    nodata = float(band.get("noDataValue", -9999))
    binary = path.with_suffix("")
    subprocess.run(["gdal_translate", "-q", "-of", "ENVI", "-ot", "Float32", str(path), str(binary)], check=True)
    values = np.fromfile(binary, dtype="<f4", count=width * height).reshape((height, width))
    return info, values, nodata


def points_on_line(coords, spacing=1.0):
    out = []
    distance = 0.0
    for start, end in zip(coords, coords[1:]):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if not length:
            continue
        count = max(1, int(math.ceil(length / spacing)))
        for step in range(count):
            t = min(1.0, step * spacing / length)
            out.append((start[0] + t * dx, start[1] + t * dy, distance + t * length))
        distance += length
    if coords:
        out.append((coords[-1][0], coords[-1][1], distance))
    return out


def sample(values, info, nodata, x, y):
    ox, px, _, oy, _, py = info["geoTransform"]
    col = int(math.floor((x - ox) / px))
    row = int(math.floor((oy - y) / abs(py)))
    if row < 0 or col < 0 or row >= values.shape[0] or col >= values.shape[1]:
        return None
    value = float(values[row, col])
    return None if not math.isfinite(value) or value == nodata else value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dem", type=Path, required=True)
    parser.add_argument("--roads", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--geojson-output", type=Path, required=True)
    args = parser.parse_args()
    info, values, nodata = read_dem(args.dem)
    roads = json.loads(args.roads.read_text())
    results = []
    features = []
    for feature in roads["features"]:
        props = feature.get("properties", {})
        name = props.get("ST_FULLNAME")
        if name not in TARGETS or feature.get("geometry", {}).get("type") != "LineString":
            continue
        coords = feature["geometry"]["coordinates"]
        samples = []
        for x, y, chainage in points_on_line(coords):
            elevation = sample(values, info, nodata, x, y)
            if elevation is not None:
                samples.append({"chainage_m": round(chainage, 3), "x_epsg26919": x, "y_epsg26919": y, "elevation_m_navd88": elevation})
        if not samples:
            continue
        elevations = np.array([sample["elevation_m_navd88"] for sample in samples], dtype=float)
        local_minima = []
        for index in range(1, len(elevations) - 1):
            if elevations[index] <= elevations[index - 1] and elevations[index] <= elevations[index + 1]:
                local_minima.append(samples[index])
        result = {
            "objectid": props.get("OBJECTID"),
            "road": name,
            "town": props.get("TOWN"),
            "source": "Acquired Maine OGIS statewide 1 m Float32 DEM artifact",
            "source_resolution_m": 1,
            "vertical_datum": "NAVD88",
            "sample_spacing_m": 1,
            "sample_count": len(samples),
            "min_m_navd88": float(elevations.min()),
            "max_m_navd88": float(elevations.max()),
            "mean_m_navd88": float(elevations.mean()),
            "min_ft_navd88": float(elevations.min() / 0.3048),
            "max_ft_navd88": float(elevations.max() / 0.3048),
            "local_minima_count": len(local_minima),
            "local_minima": local_minima[:50],
            "interpretation": "Bare-earth terrain centerline profile; not measured pavement, crown, gutter, driveway, catch basin, closure or survey elevation.",
        }
        results.append(result)
        features.append({"type": "Feature", "geometry": feature["geometry"], "properties": {k: v for k, v in result.items() if k not in {"local_minima"}}})
    grouped = {}
    for result in results:
        grouped.setdefault(result["road"], []).append(result)
    summary = {
        "schema_version": 1,
        "status": "acquired_dem_terrain_profiles_pavement_gate_open",
        "source": "Maine OGIS statewide 1 m Float32 DEM artifact recovered from existing PR #32 run 52939674998",
        "source_crs": "EPSG:26919",
        "vertical_datum": "NAVD88",
        "road_geometry_source": "Public Maine E911 road centerlines, recovered immutable GIS-005 artifact",
        "profile_spacing_m": 1,
        "road_feature_count": len(results),
        "roads": {name: {"segment_count": len(items), "min_m_navd88": min(item["min_m_navd88"] for item in items), "max_m_navd88": max(item["max_m_navd88"] for item in items), "sample_count": sum(item["sample_count"] for item in items)} for name, items in grouped.items()},
        "profiles": results,
        "cross_sections": {"status": "not_derived_from_pavement", "method": "Centerline geometry supports only a terrain corridor proxy; no classified point cloud or curb/edge geometry was acquired."},
        "infrastructure": {"road_crown": "not_verified", "gutter": "not_verified", "catch_basins": "not_verified", "driveways": "not_verified"},
    }
    args.output.write_text(json.dumps(summary, indent=2) + "\n")
    args.geojson_output.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")) + "\n")
    print(json.dumps({"output": str(args.output), "road_feature_count": len(results), "roads": list(grouped)}, indent=2))


if __name__ == "__main__":
    main()
