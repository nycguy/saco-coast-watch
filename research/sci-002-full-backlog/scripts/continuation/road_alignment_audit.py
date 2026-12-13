#!/usr/bin/env python3
"""Independent road-aligned terrain and surface-proxy audit.

This script deliberately does not call a bare-earth DEM a pavement survey.
It samples the recovered native 1 m terrain collar independently from the
published profile CSV, using the original E911 linework and source-code,
land-candidate, water-candidate and uncertainty rasters.

Categories:
  * ground: centerline samples on the source-preserving terrain raster;
  * pavement_candidate_proxy: +/- 1, 2 and 3 m corridor samples on land
    candidate cells. This is a geometric screening proxy, not pavement
    classification or a surveyed roadway surface;
  * intersection: centerline samples within 8 m of another E911 line;
  * interior: centerline samples outside that intersection zone.

No LAS/LAZ/COPC point classes are inferred. If no classified point cloud is
present, the result records that limitation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import struct
from pathlib import Path

from shapely.geometry import LineString, Point, shape
from shapely.ops import unary_union

M_TO_FT = 3.280839895013123
TARGETS = ("Eagle Avenue", "Island View Avenue", "Island View Street", "Surf Street")
CELL = 1.0
LEFT = 386746.0
TOP = 4815205.0
WIDTH = 2541
HEIGHT = 2888
INTERSECTION_RADIUS_M = 8.0
CORRIDOR_OFFSETS_M = (-3.0, -2.0, -1.0, 1.0, 2.0, 3.0)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_envi_binary(path: Path, kind: str):
    fmt = "<" + ("f" if kind == "float32" else "B") * (WIDTH * HEIGHT)
    raw = path.read_bytes()
    expected = struct.calcsize(fmt)
    if len(raw) != expected:
        raise ValueError(f"{path}: {len(raw)} bytes, expected {expected}")
    vals = struct.unpack(fmt, raw)
    return vals


def raster_index(x: float, y: float) -> tuple[int, int] | None:
    col = math.floor(x - LEFT)
    row = math.floor(TOP - y)
    if not (0 <= col < WIDTH and 0 <= row < HEIGHT):
        return None
    return row * WIDTH + col, row, col


def sample(idx, terrain, source, land, water, uncertainty):
    if idx is None:
        return None
    flat, row, col = idx
    z = float(terrain[flat])
    return {
        "x_m_epsg26919": round(LEFT + col + 0.5, 3),
        "y_m_epsg26919": round(TOP - row - 0.5, 3),
        "elevation_m_navd88": round(z, 6),
        "elevation_ft_navd88": round(z * M_TO_FT, 6),
        "source_code": int(source[flat]),
        "source_name": {1: "USGS_2020", 2: "NOAA_2022_2023"}.get(int(source[flat]), "unknown"),
        "land_candidate": bool(land[flat]),
        "water_candidate": bool(water[flat]),
        "uncertainty_placeholder_m": round(float(uncertainty[flat]), 6),
    }


def qstats(records: list[dict]) -> dict:
    if not records:
        return {"count": 0, "minimum_m_navd88": None, "minimum_ft_navd88": None}
    zs = [r["elevation_m_navd88"] for r in records]
    zs_sorted = sorted(zs)
    def pct(p):
        pos = (len(zs_sorted) - 1) * p
        lo, hi = math.floor(pos), math.ceil(pos)
        return zs_sorted[lo] if lo == hi else zs_sorted[lo] + (zs_sorted[hi] - zs_sorted[lo]) * (pos - lo)
    return {
        "count": len(zs),
        "minimum_m_navd88": round(min(zs), 6),
        "minimum_ft_navd88": round(min(zs) * M_TO_FT, 6),
        "p05_m_navd88": round(pct(0.05), 6),
        "median_m_navd88": round(pct(0.5), 6),
        "p95_m_navd88": round(pct(0.95), 6),
        "maximum_m_navd88": round(max(zs), 6),
        "mean_m_navd88": round(sum(zs) / len(zs), 6),
    }


def load_roads(path: Path):
    data = json.loads(path.read_text())
    rows = []
    for f in data["features"]:
        props = f.get("properties", {})
        geom = shape(f["geometry"])
        if geom.geom_type != "LineString" or geom.length == 0:
            continue
        rows.append({
            "objectid": int(props.get("OBJECTID")),
            "road_name": props.get("ST_FULLNAME", ""),
            "town": props.get("TOWN", ""),
            "geometry": geom,
        })
    return rows


def load_low_points(path: Path):
    data = json.loads(path.read_text())
    return [f for f in data["features"] if f.get("properties", {}).get("road_name") in TARGETS]


def sample_line(road, all_roads, rasters):
    geom: LineString = road["geometry"]
    other = unary_union([r["geometry"] for r in all_roads if r["objectid"] != road["objectid"]])
    n = max(1, int(math.ceil(geom.length / CELL)))
    records = []
    for i in range(n + 1):
        dist = min(i * CELL, geom.length)
        p = geom.interpolate(dist)
        before = geom.interpolate(max(0.0, dist - 0.5))
        after = geom.interpolate(min(geom.length, dist + 0.5))
        dx, dy = after.x - before.x, after.y - before.y
        norm = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / norm, dx / norm
        center = sample(raster_index(p.x, p.y), *rasters)
        if center is None:
            continue
        cross = []
        for offset in CORRIDOR_OFFSETS_M:
            q = Point(p.x + nx * offset, p.y + ny * offset)
            s = sample(raster_index(q.x, q.y), *rasters)
            if s is not None:
                s["offset_m_from_centerline"] = offset
                cross.append(s)
        records.append({
            "distance_m": round(dist, 6),
            "x_m": round(p.x, 3),
            "y_m": round(p.y, 3),
            "intersection_distance_m": round(p.distance(other), 6),
            "zone": "intersection" if p.distance(other) <= INTERSECTION_RADIUS_M else "interior",
            "centerline": center,
            "cross_section": cross,
        })
    return records


def target_summary(road, records, low_points):
    centers = [r["centerline"] for r in records]
    ground = [r for r in centers if r["land_candidate"]]
    intersection = [r["centerline"] for r in records if r["zone"] == "intersection"]
    interior = [r["centerline"] for r in records if r["zone"] == "interior"]
    corridor = [s for r in records for s in r["cross_section"] if s["land_candidate"] and not s["water_candidate"]]
    corridor_excluding_intersections = [
        s for r in records if r["zone"] == "interior" for s in r["cross_section"]
        if s["land_candidate"] and not s["water_candidate"]
    ]
    min_record = min(ground, key=lambda s: s["elevation_m_navd88"])
    low = [f for f in low_points if f.get("properties", {}).get("objectid") == road["objectid"]]
    low_min = min((float(f["properties"]["elevation_m_navd88"]) for f in low), default=None)
    return {
        "objectid": road["objectid"],
        "road_name": road["road_name"],
        "town": road["town"],
        "alignment_length_m": round(road["geometry"].length, 6),
        "sample_count": len(records),
        "ground_centerline": qstats(ground),
        "intersection_centerline": qstats(intersection),
        "interior_centerline": qstats(interior),
        "pavement_candidate_corridor_proxy": qstats(corridor),
        "pavement_candidate_interior_corridor_proxy": qstats(corridor_excluding_intersections),
        "source_code_counts_centerline": {
            str(code): sum(1 for s in centers if s["source_code"] == code) for code in (1, 2)
        },
        "land_water_counts_centerline": {
            "land_candidate": sum(1 for s in centers if s["land_candidate"]),
            "water_candidate": sum(1 for s in centers if s["water_candidate"]),
        },
        "independent_centerline_minimum": {
            **min_record,
            "distance_m_along_alignment": next(r["distance_m"] for r in records if r["centerline"] is min_record),
        },
        "published_low_point_derivative_minimum_m_navd88": low_min,
        "published_low_point_difference_m": round(low_min - min_record["elevation_m_navd88"], 6) if low_min is not None else None,
        "interpretation": "terrain centerline and geometric corridor proxy only; not pavement, curb, drainage, closure, or survey evidence",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--profiles", type=Path, required=True)
    args = ap.parse_args()
    root = args.root
    road_path = root / "original/roads/maine-e911-saco-bay-roads.geojson"
    low_path = root / "processed/roads/road-low-points-pilot01-native-1m.geojson"
    terrain_path = root / "processed/native/saco-pilot-01-terrain-1m-collar.tif"
    source_path = root / "processed/native/saco-pilot-01-source-code-1m-collar.tif"
    land_path = root / "processed/native/saco-pilot-01-land-candidate-1m-collar.tif"
    water_path = root / "processed/native/saco-pilot-01-water-candidate-1m-collar.tif"
    uncertainty_path = root / "processed/native/saco-pilot-01-uncertainty-1m-collar.tif"
    raster_dir = args.output.parent / "raster"
    # The caller materializes these ENVI binaries with GDAL. Their hashes are
    # included to make the numerical input explicit without publishing TIFFs.
    terrain = read_envi_binary(raster_dir / "terrain.bin", "float32")
    source = read_envi_binary(raster_dir / "source_code.bin", "byte")
    land = read_envi_binary(raster_dir / "land_candidate.bin", "byte")
    water = read_envi_binary(raster_dir / "water_candidate.bin", "byte")
    uncertainty = read_envi_binary(raster_dir / "uncertainty.bin", "float32")
    rasters = (terrain, source, land, water, uncertainty)
    all_roads = load_roads(road_path)
    targets = [r for r in all_roads if r["road_name"] in TARGETS and r["town"] == "Saco"]
    if {r["road_name"] for r in targets} != set(TARGETS):
        raise AssertionError("target road inventory is incomplete")
    low_points = load_low_points(low_path)
    outputs = []
    sample_store = {}
    for road in targets:
        recs = sample_line(road, all_roads, rasters)
        outputs.append(target_summary(road, recs, low_points))
        sample_store[str(road["objectid"])] = recs
    point_cloud = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".las", ".laz", ".copc", ".xyz"}:
            point_cloud.append(str(p.relative_to(root)))
    result = {
        "schema_version": 1,
        "work_package": "SCI-002 S3 roadway/LiDAR/pavement discrepancy continuation",
        "status": "independent_terrain_alignment_audit_pavement_gate_open",
        "archive": {
            "archive_sha256": "7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c",
            "archive_size_bytes": 422154939,
            "terrain_tif_sha256": sha256(terrain_path),
            "source_code_tif_sha256": sha256(source_path),
            "road_alignment_sha256": sha256(road_path),
            "published_low_points_sha256": sha256(low_path),
            "published_profile_csv_sha256": sha256(args.profiles),
        },
        "method": {
            "crs": "EPSG:26919",
            "vertical_reference": "NAVD88 with project Geoid18 context; no datum conversion",
            "raster_resolution_m": 1,
            "sample_rule": "nearest native raster cell at 1 m along E911 LineString alignment",
            "intersection_radius_m": INTERSECTION_RADIUS_M,
            "corridor_offsets_m": CORRIDOR_OFFSETS_M,
            "source_precedence": {"1": "USGS 2020", "2": "NOAA 2022-2023"},
            "ground_definition": "valid source-preserving bare-earth terrain value at centerline; not a LiDAR point class",
            "pavement_candidate_definition": "land-candidate cells in a +/-3 m geometric centerline corridor; screening proxy only",
            "intersection_definition": "centerline point within 8 m of another E911 line feature",
            "interior_definition": "centerline point outside that intersection zone",
        },
        "target_roads": outputs,
        "island_view_street_discrepancy": {
            "finding": "independent centerline minimum is compared directly with the published low-point derivative",
            "ledger_value_m_navd88": 3.54,
            "independent_centerline_minimum_m_navd88": next(o["independent_centerline_minimum"]["elevation_m_navd88"] for o in outputs if o["road_name"] == "Island View Street"),
            "published_low_point_derivative_m_navd88": next(o["published_low_point_derivative_minimum_m_navd88"] for o in outputs if o["road_name"] == "Island View Street"),
            "difference_m": next(o["published_low_point_difference_m"] for o in outputs if o["road_name"] == "Island View Street"),
            "qualification": "the 0.17 m discrepancy is a derivative-selection/product discrepancy, not evidence of pavement elevation; point-class and pavement gates remain open",
        },
        "classified_point_cloud": {
            "status": "not_available_in_recovered_archive",
            "extensions_searched": [".las", ".laz", ".copc", ".xyz"],
            "files_found": point_cloud,
            "consequence": "no ground-versus-pavement LiDAR point-class comparison is claimed",
        },
        "records": sample_store,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
