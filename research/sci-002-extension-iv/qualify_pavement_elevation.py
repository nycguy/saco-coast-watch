"""Reproducible pavement-specific qualification for SCI-002 Extension IV.

The analysis combines a state orthophoto-supported visible carriageway band
with original classified LiDAR. It never promotes a centerline terrain value
to a surveyed pavement value. All coordinates are EPSG:26919 unless noted.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString, shape
from shapely.ops import unary_union

FT_PER_M = 3.280839895013123
ROAD_NAMES = ("Eagle Avenue", "Island View Avenue")


def load_lines(path: Path) -> dict[str, LineString]:
    data = json.loads(path.read_text())
    lines: dict[str, LineString] = {}
    for feature in data["features"]:
        name = feature.get("properties", {}).get("ST_FULLNAME")
        if name in ROAD_NAMES and name not in lines:
            lines[name] = shape(feature["geometry"])
    missing = [name for name in ROAD_NAMES if name not in lines]
    if missing:
        raise ValueError(f"missing authoritative road alignments: {missing}")
    return lines


def station_frame(line: LineString, distance: float) -> tuple[float, float, float, float]:
    point = line.interpolate(distance)
    delta = 0.2
    before = line.interpolate(max(0.0, distance - delta))
    after = line.interpolate(min(line.length, distance + delta))
    dx, dy = after.x - before.x, after.y - before.y
    length = math.hypot(dx, dy)
    if length == 0:
        raise ValueError("zero-length tangent")
    return point.x, point.y, -dy / length, dx / length


def image_pixel(x: float, y: float, bbox: tuple[float, float, float, float], shape_: tuple[int, int]) -> tuple[int, int]:
    x0, y0, x1, y1 = bbox
    width, height = shape_
    px = int(round((x - x0) / (x1 - x0) * (width - 1)))
    py = int(round((y1 - y) / (y1 - y0) * (height - 1)))
    return px, py


def pavement_run(
    image: np.ndarray,
    center_x: float,
    center_y: float,
    normal_x: float,
    normal_y: float,
    bbox: tuple[float, float, float, float],
    offsets: np.ndarray | None = None,
) -> tuple[float, float] | None:
    """Return the contiguous visible pavement run containing the centerline.

    The screen is deliberately conservative: a station is supported only when
    the centerline pixel itself is neutral, bright pavement. This prevents
    sand, vegetation, shadows, driveways and intersection edges from being
    silently treated as pavement.
    """
    if offsets is None:
        offsets = np.arange(-10.0, 10.0001, 0.15)
    height, width = image.shape[:2]
    good: list[bool] = []
    for offset in offsets:
        x = center_x + normal_x * float(offset)
        y = center_y + normal_y * float(offset)
        px, py = image_pixel(x, y, bbox, (width, height))
        if px < 0 or py < 0 or px >= width or py >= height:
            good.append(False)
            continue
        rgb = image[py, px, :3].astype(float)
        good.append(float(rgb.mean()) >= 180.0 and float(rgb.max() - rgb.min()) <= 25.0)
    center = len(good) // 2
    if not good[center]:
        return None
    left = center
    right = center
    while left > 0 and good[left - 1]:
        left -= 1
    while right < len(good) - 1 and good[right + 1]:
        right += 1
    return float(offsets[left]), float(offsets[right])


def orthophoto_profiles(
    lines: dict[str, LineString], image_path: Path, bbox: tuple[float, float, float, float]
) -> list[dict[str, object]]:
    image = np.asarray(Image.open(image_path).convert("RGB"))
    rows: list[dict[str, object]] = []
    for road, line in lines.items():
        for distance in np.arange(0.0, line.length + 1e-9, 3.0):
            x, y, nx, ny = station_frame(line, float(distance))
            run = pavement_run(image, x, y, nx, ny, bbox)
            row: dict[str, object] = {
                "road": road,
                "distance_m": round(float(distance), 3),
                "x_epsg26919": round(x, 3),
                "y_epsg26919": round(y, 3),
                "pavement_status": "supported" if run else "ambiguous_or_not_visible",
                "left_offset_m": "" if run is None else round(run[0], 3),
                "right_offset_m": "" if run is None else round(run[1], 3),
                "width_m": "" if run is None else round(run[1] - run[0], 3),
            }
            rows.append(row)
    return rows


def robust_edges(rows: list[dict[str, object]], road: str) -> tuple[float, float, int, int]:
    supported = [r for r in rows if r["road"] == road and r["pavement_status"] == "supported"]
    if not supported:
        raise ValueError(f"no supported orthophoto stations for {road}")
    left = float(np.median([float(r["left_offset_m"]) for r in supported]))
    right = float(np.median([float(r["right_offset_m"]) for r in supported]))
    total = sum(1 for r in rows if r["road"] == road)
    return left, right, len(supported), total


def load_ground_points(paths: Iterable[Path]) -> np.ndarray:
    import laspy

    transformer = Transformer.from_crs(3857, 26919, always_xy=True)
    chunks: list[np.ndarray] = []
    for path in paths:
        las = laspy.read(path)
        mask = np.asarray(las.classification) == 2
        x, y = transformer.transform(np.asarray(las.x)[mask], np.asarray(las.y)[mask])
        chunks.append(np.column_stack((x, y, np.asarray(las.z)[mask])))
    return np.vstack(chunks) if chunks else np.empty((0, 3))


def point_metrics(points: np.ndarray, line: LineString, left: float, right: float) -> dict[str, object]:
    projected: list[tuple[float, float, float]] = []
    for x, y, z in points:
        # A short line projection is sufficient after selecting the AOI leaves.
        point = shape({"type": "Point", "coordinates": (float(x), float(y))})
        distance = line.project(point)
        projected_point = line.interpolate(distance)
        if distance <= 1e-8 or distance >= line.length - 1e-8:
            before = line.interpolate(max(0.0, distance - 0.2))
            after = line.interpolate(min(line.length, distance + 0.2))
            tx, ty = after.x - before.x, after.y - before.y
            dot = (point.x - projected_point.x) * tx + (point.y - projected_point.y) * ty
            if (distance <= 1e-8 and dot < -0.01) or (distance >= line.length - 1e-8 and dot > 0.01):
                continue
        px, py, nx, ny = station_frame(line, distance)
        offset = (x - px) * nx + (y - py) * ny
        if left <= offset <= right:
            projected.append((distance, offset, z))
    values = np.asarray([row[2] for row in projected], dtype=float)
    result: dict[str, object] = {
        "point_count": int(len(values)),
        "vertical_units": "metres",
        "vertical_reference": "USGS EPT source metadata; NAVD88 qualification retained from source package",
    }
    if len(values):
        result.update({
            "min_m": round(float(np.min(values)), 4),
            "p05_m": round(float(np.quantile(values, 0.05)), 4),
            "median_m": round(float(np.median(values)), 4),
            "mean_m": round(float(np.mean(values)), 4),
            "p95_m": round(float(np.quantile(values, 0.95)), 4),
            "max_m": round(float(np.max(values)), 4),
            "median_ft": round(float(np.median(values) * FT_PER_M), 2),
        })
    return result


def municipal_intersections(lines: dict[str, LineString], paths: dict[str, Path]) -> dict[str, object]:
    output: dict[str, object] = {}
    for scenario, path in paths.items():
        features = json.loads(path.read_text())["features"]
        union = unary_union([shape(feature["geometry"]) for feature in features])
        output[scenario] = {}
        for road, line in lines.items():
            length = line.intersection(union).length
            output[scenario][road] = {
                "intersection_m": round(float(length), 3),
                "intersection_ft": round(float(length * FT_PER_M), 1),
                "feature_count": len(features),
            }
    return output


def write_map(
    lines: dict[str, LineString],
    rows: list[dict[str, object]],
    image_path: Path,
    bbox: tuple[float, float, float, float],
    out: Path,
) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(10, 7), dpi=160)
    image = np.asarray(Image.open(image_path).convert("RGB"))
    x0, y0, x1, y1 = bbox
    ax.imshow(image, extent=(x0, x1, y0, y1), origin="upper")
    for road, line in lines.items():
        xs, ys = line.xy
        ax.plot(xs, ys, linewidth=2.0, label=f"{road} alignment")
        road_rows = [r for r in rows if r["road"] == road and r["pavement_status"] == "supported"]
        ax.scatter([r["x_epsg26919"] for r in road_rows], [r["y_epsg26919"] for r in road_rows], s=8)
        ax.text(line.coords[0][0], line.coords[0][1], road, fontsize=8)
    candidates = {
        "Eagle candidate 8.79 ft": (387913.012759, 4813920.525150),
        "Island View candidate 9.51 ft": (387901.181864, 4813993.332975),
    }
    for label, (x, y) in candidates.items():
        ax.scatter([x], [y], marker="x", s=40, linewidths=1.5, label=label)
    ax.set_aspect("equal")
    ax.set_xlabel("Easting, EPSG:26919 metres")
    ax.set_ylabel("Northing, EPSG:26919 metres")
    ax.set_title("SCI-002 Extension IV: orthophoto-supported pavement stations")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--roads", type=Path, required=True)
    parser.add_argument("--orthophoto", type=Path, required=True)
    parser.add_argument("--orthophoto-bbox", type=float, nargs=4, required=True)
    parser.add_argument("--laz", type=Path, nargs="+", required=True)
    parser.add_argument("--hat", type=Path, required=True)
    parser.add_argument("--slr-1-6", type=Path, required=True)
    parser.add_argument("--slr-3-9", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    lines = load_lines(args.roads)
    profiles = orthophoto_profiles(lines, args.orthophoto, tuple(args.orthophoto_bbox))
    with (args.out / "pavement-profile.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(profiles[0]))
        writer.writeheader()
        writer.writerows(profiles)
    points = load_ground_points(args.laz)
    metrics: dict[str, object] = {"analysis": "research_only_pavement_supported_ground", "roads": {}}
    for road, line in lines.items():
        left, right, supported, total = robust_edges(profiles, road)
        full = point_metrics(points, line, left, right)
        access_points = point_metrics(points, line, left, right)
        # The same point function is reused with a clipped point set below so
        # access and interior windows cannot be confused in the report.
        projected = []
        for x, y, z in points:
            p = shape({"type": "Point", "coordinates": (float(x), float(y))})
            d = line.project(p)
            if 0 <= d <= line.length:
                projected_point = line.interpolate(d)
                if d <= 1e-8 or d >= line.length - 1e-8:
                    before = line.interpolate(max(0.0, d - 0.2))
                    after = line.interpolate(min(line.length, d + 0.2))
                    tx, ty = after.x - before.x, after.y - before.y
                    dot = (p.x - projected_point.x) * tx + (p.y - projected_point.y) * ty
                    if (d <= 1e-8 and dot < -0.01) or (d >= line.length - 1e-8 and dot > 0.01):
                        continue
                px, py, nx, ny = station_frame(line, d)
                offset = (x - px) * nx + (y - py) * ny
                if left <= offset <= right:
                    projected.append((d, x, y, z))
        selected = np.asarray(projected, dtype=float)
        def window(start: float, end: float) -> dict[str, object]:
            subset = selected[(selected[:, 0] >= start) & (selected[:, 0] <= end)] if len(selected) else np.empty((0, 4))
            return point_metrics(subset[:, 1:4], line, left, right) if len(subset) else {"point_count": 0}
        metrics["roads"][road] = {
            "line_length_m": round(float(line.length), 3),
            "orthophoto_supported_stations": supported,
            "orthophoto_total_stations": total,
            "median_band_left_offset_m": left,
            "median_band_right_offset_m": right,
            "all_band": full,
            "intersection_access_0_15m": window(0.0, 15.0),
            "interior_20m_to_end_minus_10m": window(20.0, max(20.0, line.length - 10.0)),
            "interpretation": "class-2 ground points within a visible orthophoto-supported band; not a pavement survey",
        }
    municipal = municipal_intersections(lines, {"HAT": args.hat, "HAT_plus_1_6_feet": args.slr_1_6, "HAT_plus_3_9_feet": args.slr_3_9})
    (args.out / "pavement-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    (args.out / "municipal-comparison.json").write_text(json.dumps(municipal, indent=2) + "\n")
    write_map(lines, profiles, args.orthophoto, tuple(args.orthophoto_bbox), args.out / "pavement-stations-map.png")


if __name__ == "__main__":
    main()
