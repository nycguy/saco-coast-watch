#!/usr/bin/env python3
"""Reproducible GIS-005 roadway-elevation quality-control analysis.

The script intentionally keeps raw source data outside the public repository.  It
accepts the materialized research archive and the downloaded EPT LAZ leaves as
inputs, then publishes only compact derived evidence and provenance.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import laspy
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape


FT_PER_M = 3.280839895013123
TARGETS = {
    "Eagle Avenue": {
        "objectid": 103722,
        "candidate_x": 387913.0127587847,
        "candidate_y": 4813920.525149897,
        "reported_m": 2.680000066757202,
    },
    "Island View Avenue": {
        "objectid": 104666,
        "candidate_x": 387901.18186419754,
        "candidate_y": 4813993.332975308,
        "reported_m": 2.9000000953674316,
    },
}


@dataclass(frozen=True)
class RasterSource:
    name: str
    path: Path
    expected_crs: str
    precedence: int
    source_code: int | None
    period: str
    vertical_reference: str


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def transform_points(points: Iterable[tuple[float, float]], source_crs: str, target_crs: str) -> list[tuple[float, float]]:
    if source_crs == target_crs:
        return list(points)
    transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)
    return [transformer.transform(x, y) for x, y in points]


def raster_metadata(source: RasterSource) -> dict[str, Any]:
    with rasterio.open(source.path) as dataset:
        return {
            "name": source.name,
            "path_basename": source.path.name,
            "crs": dataset.crs.to_string() if dataset.crs else None,
            "expected_crs": source.expected_crs,
            "resolution_m": list(dataset.res),
            "bounds": [dataset.bounds.left, dataset.bounds.bottom, dataset.bounds.right, dataset.bounds.top],
            "dtype": dataset.dtypes[0],
            "nodata": dataset.nodata,
            "area_or_point": dataset.tags().get("AREA_OR_POINT"),
            "period": source.period,
            "vertical_reference": source.vertical_reference,
            "precedence": source.precedence,
            "source_code": source.source_code,
        }


def sample_one(source: RasterSource, point_26919: tuple[float, float]) -> dict[str, Any]:
    with rasterio.open(source.path) as dataset:
        point = transform_points([point_26919], "EPSG:26919", dataset.crs.to_string())[0]
        row, col = dataset.index(*point)
        if not (0 <= row < dataset.height and 0 <= col < dataset.width):
            return {"value_m": None, "row": None, "col": None, "sample_x": None, "sample_y": None}
        value = next(dataset.sample([point], indexes=1, masked=True))
        if np.ma.is_masked(value[0]) or not np.isfinite(float(value[0])) or float(value[0]) <= -900000:
            return {"value_m": None, "row": row, "col": col, "sample_x": point[0], "sample_y": point[1]}
        center_x, center_y = dataset.xy(row, col)
        return {
            "value_m": float(value[0]),
            "row": int(row),
            "col": int(col),
            "sample_x": float(center_x),
            "sample_y": float(center_y),
            "offset_to_cell_center_m": math.hypot(center_x - point[0], center_y - point[1]),
        }


def sample_raster_at_points(source: RasterSource, points: list[tuple[float, float]]) -> list[float | None]:
    with rasterio.open(source.path) as dataset:
        transformed = transform_points(points, "EPSG:26919", dataset.crs.to_string())
        out: list[float | None] = []
        # rasterio.sample uses nearest-neighbor sampling for these native grids.
        for value in dataset.sample(transformed, indexes=1, masked=True):
            if np.ma.is_masked(value[0]) or not np.isfinite(float(value[0])) or float(value[0]) <= -900000:
                out.append(None)
            else:
                out.append(float(value[0]))
        return out


def load_features(path: Path) -> list[dict[str, Any]]:
    return read_json(path)["features"]


def line_points(line: LineString, spacing_m: float = 1.0) -> tuple[list[tuple[float, float]], list[float]]:
    distances = list(np.arange(0, line.length, spacing_m))
    if not distances or distances[-1] != line.length:
        distances.append(line.length)
    points = [line.interpolate(float(distance)) for distance in distances]
    return [(point.x, point.y) for point in points], [float(distance) for distance in distances]


def nearest_adjacent_roads(candidate: Point, target_objectid: int, roads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    nearby = []
    for feature in roads:
        props = feature["properties"]
        if int(props.get("OBJECTID")) == target_objectid:
            continue
        geom = shape(feature["geometry"])
        distance = candidate.distance(geom)
        if distance <= 15:
            nearby.append({"road": props.get("ST_FULLNAME"), "objectid": props.get("OBJECTID"), "distance_m": float(distance)})
    return sorted(nearby, key=lambda item: item["distance_m"])[:5]


def lidar_records(las_dir: Path, target: tuple[float, float], radius_m: float = 15.0) -> list[dict[str, Any]]:
    transformer = Transformer.from_crs("EPSG:3857", "EPSG:26919", always_xy=True)
    target_x, target_y = target
    records: list[dict[str, Any]] = []
    for path in sorted(las_dir.glob("*.laz")):
        las = laspy.read(path)
        # EPT stores these leaves in EPSG:3857.  Limit work before the CRS transform.
        x_web = np.asarray(las.x)
        y_web = np.asarray(las.y)
        x_utm, y_utm = transformer.transform(x_web, y_web)
        distance = np.hypot(x_utm - target_x, y_utm - target_y)
        ground = np.asarray(las.classification) == 2
        selected = ground & (distance <= radius_m)
        for x, y, z, dist in zip(x_utm[selected], y_utm[selected], np.asarray(las.z)[selected], distance[selected]):
            records.append({"x": float(x), "y": float(y), "z_m": float(z), "distance_m": float(dist), "file": path.name, "classification": 2})
    return sorted(records, key=lambda item: item["distance_m"])


def lidar_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    summary: dict[str, Any] = {"radius_m": 15, "ground_point_count": len(records), "radii": {}}
    for radius in (0.5, 1, 2, 3, 5, 10, 15):
        values = np.array([item["z_m"] for item in records if item["distance_m"] <= radius], dtype=float)
        if not values.size:
            summary["radii"][str(radius)] = {"count": 0}
            continue
        summary["radii"][str(radius)] = {
            "count": int(values.size),
            "min_m": float(values.min()),
            "p05_m": float(np.percentile(values, 5)),
            "median_m": float(np.median(values)),
            "mean_m": float(values.mean()),
            "p95_m": float(np.percentile(values, 95)),
            "max_m": float(values.max()),
            "median_ft_navd88": float(np.median(values) * FT_PER_M),
        }
    if records:
        summary["nearest_ground_point"] = records[0]
    return summary


def profile(line: LineString, sources: list[RasterSource], spacing_m: float = 1.0) -> list[dict[str, Any]]:
    points, distances = line_points(line, spacing_m)
    values = {source.name: sample_raster_at_points(source, points) for source in sources}
    rows = []
    for index, (point, distance) in enumerate(zip(points, distances)):
        row = {"distance_m": distance, "x": point[0], "y": point[1]}
        for source in sources:
            value = values[source.name][index]
            row[source.name] = value
        rows.append(row)
    return rows


def cross_section(line: LineString, distance: float, sources: list[RasterSource], half_width_m: float = 20.0) -> list[dict[str, Any]]:
    center = line.interpolate(distance)
    before = line.interpolate(max(0, distance - 1))
    after = line.interpolate(min(line.length, distance + 1))
    dx, dy = after.x - before.x, after.y - before.y
    norm = math.hypot(dx, dy) or 1
    nx, ny = -dy / norm, dx / norm
    offsets = list(np.arange(-half_width_m, half_width_m + 0.01, 1.0))
    points = [(center.x + offset * nx, center.y + offset * ny) for offset in offsets]
    sampled = {source.name: sample_raster_at_points(source, points) for source in sources}
    rows = []
    for i, (offset, point) in enumerate(zip(offsets, points)):
        row = {"offset_m": float(offset), "x": point[0], "y": point[1]}
        for source in sources:
            row[source.name] = sampled[source.name][i]
        rows.append(row)
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else []
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def annotated_plot(name: str, profile_rows: list[dict[str, Any]], cross_rows: list[dict[str, Any]], target: dict[str, Any], output: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(11, 8), constrained_layout=True)
    for field, color in (("USGS_2020", "#396ab1"), ("NOAA_2022_23", "#cc2529"), ("COMPOSITE", "#222222")):
        axes[0].plot([row["distance_m"] for row in profile_rows], [row[field] for row in profile_rows], label=field.replace("_", " "), linewidth=1.1, color=color)
    candidate_distance = target["distance_from_start_m"]
    axes[0].axvline(candidate_distance, color="#e68a00", linestyle="--", label=f"candidate {candidate_distance:.2f} m")
    axes[0].set_title(f"{name}: longitudinal elevation profile")
    axes[0].set_xlabel("Distance from source road-line start (m)")
    axes[0].set_ylabel("Elevation (m NAVD88)")
    axes[0].grid(alpha=0.25)
    axes[0].legend(fontsize=8, ncol=4)
    for field, color in (("USGS_2020", "#396ab1"), ("NOAA_2022_23", "#cc2529"), ("COMPOSITE", "#222222")):
        axes[1].plot([row["offset_m"] for row in cross_rows], [row[field] for row in cross_rows], label=field.replace("_", " "), linewidth=1.1, color=color)
    axes[1].axvline(0, color="#e68a00", linestyle="--", label="road centerline candidate")
    axes[1].set_title(f"{name}: 40 m cross-section at candidate")
    axes[1].set_xlabel("Perpendicular offset from centerline (m)")
    axes[1].set_ylabel("Elevation (m NAVD88)")
    axes[1].grid(alpha=0.25)
    axes[1].legend(fontsize=8, ncol=4)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180)
    plt.close(fig)


def make_sources(terrain_root: Path) -> list[RasterSource]:
    original = terrain_root / "original"
    processed = terrain_root / "processed"
    return [
        RasterSource("USGS_2020", original / "maine-dem/USGS_1M_SacoBay_2020_A20_crop.tif", "EPSG:26919", 1, 1, "2020-05-17 to 2020-06-10", "NAVD88; research metadata identifies Geoid18"),
        RasterSource("NOAA_2022_23", original / "noaa-usace-2014/2022_385000e_4815000n_dem.tif", "EPSG:6348", 2, 2, "2022-10-06 to 2023-12-16", "NAVD88; source metadata must be retained with its stated geoid realization"),
        RasterSource("COMPOSITE", processed / "native/saco-pilot-01-terrain-1m-collar.tif", "EPSG:26919", 3, None, "derived", "NAVD88 research composite"),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terrain-root", type=Path, required=True)
    parser.add_argument("--las-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    terrain = args.terrain_root
    output = args.output
    roads_path = terrain / "original/saco-pilot-01-roads.geojson"
    candidates_path = terrain / "processed/roads/road-low-points-pilot01-native-1m.geojson"
    source_code_path = terrain / "processed/native/saco-pilot-01-source-code-1m-collar.tif"
    sources = make_sources(terrain)
    roads = load_features(roads_path)
    candidates = load_features(candidates_path)
    candidate_by_name = {feature["properties"]["road_name"]: feature for feature in candidates}
    results: dict[str, Any] = {
        "schema_version": 1,
        "analysis": "SCI-002 / GIS-005 roadway elevation QC",
        "units": {"horizontal": "metres EPSG:26919", "vertical": "metres NAVD88 unless noted", "conversion": "1 m = 3.280839895013123 ft"},
        "sampling": {"raster_method": "native-grid nearest neighbor", "lidar_classes": [2], "nodata_policy": "preserve missing; never convert to zero or bridge gaps", "source_precedence": {"2": "NOAA 2022-2023", "1": "USGS 2020", "0": "NoData"}},
        "lidar_source": {"dataset": "USGS Lidar South Coastal Maine 2020 QL2", "ept_metadata": "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/ME_SouthCoastal_1_2020/ept.json", "stored_point_crs": "EPSG:3857", "analysis_crs": "EPSG:26919", "classification_used": 2},
        "sources": [raster_metadata(source) for source in sources],
        "targets": {},
        "candidate_audit": {},
    }
    profile_dir = output / "profiles"
    map_dir = output / "figures"
    all_profile_rows: list[dict[str, Any]] = []
    for name, expected in TARGETS.items():
        feature = candidate_by_name[name]
        point = shape(feature["geometry"])
        road_feature = next(item for item in roads if int(item["properties"]["OBJECTID"]) == expected["objectid"])
        line = shape(road_feature["geometry"])
        distance = line.project(point)
        profile_rows = profile(line, sources)
        cross_rows = cross_section(line, distance, sources)
        write_csv(profile_dir / f"{name.lower().replace(' ', '-')}-longitudinal.csv", profile_rows)
        write_csv(profile_dir / f"{name.lower().replace(' ', '-')}-cross-section.csv", cross_rows)
        point_samples = {source.name: sample_one(source, (point.x, point.y)) for source in sources}
        with rasterio.open(source_code_path) as code_raster:
            code_point = transform_points([(point.x, point.y)], "EPSG:26919", code_raster.crs.to_string())[0]
            code_value = next(code_raster.sample([code_point], indexes=1))[0]
        lidar = lidar_records(args.las_dir, (point.x, point.y))
        nearest = nearest_adjacent_roads(point, expected["objectid"], roads)
        target_result = {
            "objectid": expected["objectid"],
            "candidate_x": point.x,
            "candidate_y": point.y,
            "reported_m": expected["reported_m"],
            "reported_ft": expected["reported_m"] * FT_PER_M,
            "road_length_m": line.length,
            "distance_from_start_m": distance,
            "distance_from_end_m": line.length - distance,
            "candidate_geometry_exactly_on_centerline": point.distance(line) < 1e-6,
            "nearest_adjacent_roads": nearest,
            "source_code_at_candidate": int(code_value),
            "source_samples": point_samples,
            "classified_lidar_2020_ground_class_2": lidar_summary(lidar),
            "interpretation": "terrain cell / classified-ground evidence at an E911 centerline coordinate; not a pavement survey",
        }
        results["targets"][name] = target_result
        annotated_plot(name, profile_rows, cross_rows, target_result, map_dir / f"{name.lower().replace(' ', '-')}-profile.png")
        for row in profile_rows:
            all_profile_rows.append({"road_name": name, **row})
    write_csv(profile_dir / "target-longitudinal-profiles.csv", all_profile_rows)

    composite, code = sources[2], source_code_path
    audit_rows = []
    with rasterio.open(code) as code_ds:
        for feature in candidates:
            props = feature["properties"]
            name = props["road_name"]
            x, y = shape(feature["geometry"]).x, shape(feature["geometry"]).y
            sample = sample_one(composite, (x, y))
            code_point = transform_points([(x, y)], "EPSG:26919", code_ds.crs.to_string())[0]
            code_value = next(code_ds.sample([code_point], indexes=1))[0]
            stored = float(props["elevation_m_navd88"])
            actual = sample["value_m"]
            audit_rows.append({"road_name": name, "objectid": props["objectid"], "x": x, "y": y, "stored_m": stored, "composite_m": actual, "difference_m": None if actual is None else actual - stored, "source_code": int(code_value)})
    results["candidate_audit"] = {"candidate_count": len(audit_rows), "exact_value_matches_at_1e-5_m": sum(row["difference_m"] is not None and abs(row["difference_m"]) <= 1e-5 for row in audit_rows), "missing_composite_samples": sum(row["composite_m"] is None for row in audit_rows), "max_abs_difference_m": max(abs(row["difference_m"]) for row in audit_rows if row["difference_m"] is not None), "source_code_counts": {str(code): sum(row["source_code"] == code for row in audit_rows) for code in sorted({row["source_code"] for row in audit_rows})}}
    write_csv(output / "candidate-audit-145.csv", audit_rows)
    write_json(output / "road-elevation-qc.json", results)
    print(json.dumps({"targets": list(results["targets"]), "candidate_audit": results["candidate_audit"]}, indent=2))


if __name__ == "__main__":
    main()
