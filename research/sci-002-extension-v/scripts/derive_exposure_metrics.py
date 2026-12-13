#!/usr/bin/env python3
"""Derive exact road-centerline intersections with public hazard polygons.

Inputs are public ArcGIS JSON responses and an EPSG:26919 road GeoJSON.  The
output is deliberately limited to geometry metrics and provenance.  It does
not infer pavement elevation, flooding, closure, depth, or risk.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from shapely.geometry import Polygon, shape
from shapely.ops import unary_union


def arcgis_polygon_union(response: dict, clip):
    """Convert ArcGIS rings using the documented clockwise-shell convention."""
    shells = []
    holes = []
    for feature in response.get("features", []):
        for ring in feature.get("geometry", {}).get("rings", []):
            signed_area = sum(
                x1 * y2 - x2 * y1
                for (x1, y1), (x2, y2) in zip(ring, ring[1:])
            ) / 2
            polygon = Polygon(ring)
            if not polygon.is_valid:
                polygon = polygon.buffer(0)
            (shells if signed_area < 0 else holes).append(polygon)
    if not shells:
        return clip.difference(clip)
    result = unary_union(shells)
    if holes:
        result = result.difference(unary_union(holes))
    return result.intersection(clip)


def derive(roads_response: dict, aoi_response: dict, hazard_responses: dict) -> dict:
    aoi = unary_union([shape(f["geometry"]) for f in aoi_response["features"]])
    roads = []
    for feature in roads_response["features"]:
        line = shape(feature["geometry"]).intersection(aoi)
        if line.is_empty or line.length == 0:
            continue
        p = feature.get("properties", {})
        roads.append({
            "source_objectid": p.get("OBJECTID", feature.get("id")),
            "road_name": p.get("ST_FULLNAME") or p.get("RDNAME"),
            "rdname": p.get("RDNAME"),
            "line": line,
        })

    unions = {name: arcgis_polygon_union(response, aoi)
              for name, response in hazard_responses.items()}
    segments = []
    grouped = defaultdict(lambda: {"segment_count": 0, "aoi_length_m": 0.0,
                                   "scenarios": {}})
    for road in roads:
        length = road["line"].length
        item = {"source_objectid": road["source_objectid"],
                "road_name": road["road_name"], "rdname": road["rdname"],
                "aoi_length_m": round(length, 3), "scenarios": {}}
        for scenario, polygon in unions.items():
            intersected = road["line"].intersection(polygon).length
            item["scenarios"][scenario] = {
                "length_m": round(intersected, 3),
                "fraction": round(intersected / length, 6),
            }
        segments.append(item)
        g = grouped[road["road_name"]]
        g["segment_count"] += 1
        g["aoi_length_m"] += length
        for scenario, metric in item["scenarios"].items():
            g["scenarios"].setdefault(scenario, {"length_m": 0.0})
            g["scenarios"][scenario]["length_m"] += metric["length_m"]

    by_road = []
    for name, value in sorted(grouped.items()):
        value["aoi_length_m"] = round(value["aoi_length_m"], 3)
        for metric in value["scenarios"].values():
            metric["length_m"] = round(metric["length_m"], 3)
            metric["fraction"] = round(metric["length_m"] / value["aoi_length_m"], 6)
        by_road.append({"road_name": name, **value})
    return {"crs": "EPSG:26919", "road_segments": segments,
            "road_summary": by_road}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--roads", type=Path, required=True)
    parser.add_argument("--aoi", type=Path, required=True)
    parser.add_argument("--hat", type=Path, required=True)
    parser.add_argument("--hat-plus-1-6", type=Path, required=True)
    parser.add_argument("--hat-plus-3-9", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.roads.open() as f: roads = json.load(f)
    with args.aoi.open() as f: aoi = json.load(f)
    hazard = {}
    for name, path in (("HAT", args.hat), ("HAT_plus_1_6", args.hat_plus_1_6),
                       ("HAT_plus_3_9", args.hat_plus_3_9)):
        with path.open() as f: hazard[name] = json.load(f)
    result = derive(roads, aoi, hazard)
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
