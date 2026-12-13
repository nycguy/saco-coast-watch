#!/usr/bin/env python3
"""Build a compact, hypothetical AOI roadway topology and exposure sensitivity product."""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.ops import unary_union


def components(edges):
    adjacency = collections.defaultdict(set)
    for a, b, _owners, _length in edges:
        if a != b:
            adjacency[a].add(b)
            adjacency[b].add(a)
    seen, sizes = set(), []
    for node in adjacency:
        if node in seen:
            continue
        stack, seen_component = [node], set()
        while stack:
            current = stack.pop()
            if current in seen_component:
                continue
            seen_component.add(current)
            seen.add(current)
            stack.extend(adjacency[current] - seen_component)
        sizes.append(len(seen_component))
    return {"node_count": len(adjacency), "component_count": len(sizes), "largest_component_nodes": max(sizes) if sizes else 0, "component_sizes_desc": sorted(sizes, reverse=True)}


def node(coord):
    return tuple(round(value, 2) for value in coord)


def build_edges(road_path: Path, aoi_path: Path):
    roads = json.loads(road_path.read_text())["features"]
    aoi = shape(json.loads(aoi_path.read_text())["features"][0]["geometry"])
    originals = []
    point_intersections = 0
    for feature in roads:
        clipped = shape(feature["geometry"]).intersection(aoi)
        if clipped.is_empty:
            continue
        if clipped.geom_type == "Point":
            point_intersections += 1
            continue
        if clipped.geom_type == "LineString":
            originals.append((feature["properties"]["OBJECTID"], clipped))
        elif clipped.geom_type == "MultiLineString":
            originals.extend((feature["properties"]["OBJECTID"], part) for part in clipped.geoms)
    noded = unary_union([geometry for _oid, geometry in originals])
    pieces = list(noded.geoms) if hasattr(noded, "geoms") else [noded]
    edges = []
    for piece in pieces:
        owners = []
        for oid, original in originals:
            # A piece is assigned only when the original line covers its full
            # length.  Crossings at a single node therefore do not create a
            # false owner.
            if piece.intersection(original).length / max(piece.length, 1e-9) > 0.999:
                owners.append(oid)
        if not owners:
            raise ValueError("noded road piece could not be assigned to a source segment")
        coords = list(piece.coords)
        edges.append((node(coords[0]), node(coords[-1]), tuple(sorted(owners)), float(piece.length)))
    return roads, originals, edges, point_intersections


def build_noded_edges(originals, snap_tolerance_m=0.5):
    """Split each clipped line at source vertices and pairwise intersections."""
    split_points = [[] for _ in originals]
    for index, (_oid, geometry) in enumerate(originals):
        for coordinate in geometry.coords:
            point = Point(coordinate)
            split_points[index].append(geometry.project(point))
    for index, (_oid, geometry) in enumerate(originals):
        for other_index in range(index + 1, len(originals)):
            other = originals[other_index][1]
            intersection = geometry.intersection(other)
            pieces = list(intersection.geoms) if hasattr(intersection, "geoms") and intersection.geom_type in ("MultiPoint", "GeometryCollection") else [intersection]
            for piece in pieces:
                if piece.is_empty or piece.geom_type != "Point":
                    continue
                split_points[index].append(geometry.project(piece))
                split_points[other_index].append(other.project(piece))

    def snapped(point):
        return (
            round(point.x / snap_tolerance_m) * snap_tolerance_m,
            round(point.y / snap_tolerance_m) * snap_tolerance_m,
        )

    noded = []
    for (oid, geometry), distances in zip(originals, split_points):
        ordered = sorted(set(round(distance, 8) for distance in distances))
        for start, end in zip(ordered, ordered[1:]):
            if end - start > 0.001:
                noded.append((snapped(geometry.interpolate(start)), snapped(geometry.interpolate(end)), (oid,), end - start))
    return noded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--roads", type=Path, required=True)
    parser.add_argument("--aoi", type=Path, required=True)
    parser.add_argument("--exposure", type=Path, required=True)
    parser.add_argument("--buildings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    roads, originals, endpoint_edges, point_intersections = build_edges(args.roads, args.aoi)
    noded_edges = build_noded_edges(originals)
    exposure = json.loads(args.exposure.read_text())
    by_scenario = {}
    for scenario in ("HAT", "HAT_plus_1_6", "HAT_plus_3_9"):
        segment_ids = {item["source_objectid"] for item in exposure["segments"] if item[scenario + "_length_m"] > 0}
        remaining = [edge for edge in noded_edges if not (set(edge[2]) & segment_ids)]
        removed = [edge for edge in noded_edges if set(edge[2]) & segment_ids]
        by_scenario[scenario] = {
            "source_segments_with_nonzero_exposure": len(segment_ids),
            "noded_pieces_removed_by_segment_proxy": len(removed),
            "noded_length_removed_m": round(sum(edge[3] for edge in removed), 3),
            "noded_length_remaining_m": round(sum(edge[3] for edge in remaining), 3),
            "hypothetical_topology": components(remaining),
            "interpretation": "graph sensitivity only; this is not a closure, access, travel-time, or flood prediction",
        }

    buildings = json.loads(args.buildings.read_text())["building_footprints_vulnerability"]
    area = buildings["exact_aoi_footprint_area_m2"]
    area_by_score = buildings["area_m2_by_va_score_exact_aoi"]
    scores = buildings["source_score_distribution_exact_aoi"]
    building_summary = {
        "exact_aoi_features": buildings["exact_aoi_intersecting_features"],
        "exact_aoi_area_m2": area,
        "envelope_features_before_exact_intersection": buildings["source_features_returned_by_envelope"],
        "envelope_false_positive_features_excluded": buildings["envelope_false_positive_features_excluded"],
        "envelope_false_positive_record_fraction": round(buildings["envelope_false_positive_features_excluded"] / buildings["source_features_returned_by_envelope"], 6),
        "score_counts": scores,
        "score_area_m2": area_by_score,
        "score_area_fraction": {score: round(value / area, 6) for score, value in area_by_score.items()},
        "critical_comp_score_ge_2_exact_aoi_features": 0,
        "geometry_gate": "exact polygon scenario unions are not republished from the restricted ArcGIS response; preserve the source response hash and re-run the exact-AOI intersection in an authorized private workspace before any building-depth or damage inference",
    }
    output = {
        "assignment": "SCI-002 Extension VII",
        "workstream": "full-AOI roadway network, infrastructure and building sensitivity",
        "maturity": "research-only / hypothetical topology sensitivity",
        "crs": "EPSG:26919 native projected analysis",
        "road_source_feature_count": len(roads),
        "road_line_segments_clipped": len(set(oid for oid, _geometry in originals)),
        "road_clipped_geometry_parts": len(originals),
        "road_point_only_intersections_excluded": point_intersections,
        "noded_network": {
            "noded_piece_count": len(noded_edges),
            "noded_node_count": len({node for edge in noded_edges for node in edge[:2]}),
            "noded_length_m": round(sum(edge[3] for edge in noded_edges), 3),
            "base_topology": components(noded_edges),
            "snap_tolerance_m": 0.5,
            "endpoint_graph": {
                "edge_count": len(endpoint_edges),
                "node_count": len({node for edge in endpoint_edges for node in edge[:2]}),
                "topology": components(endpoint_edges),
            },
        },
        "scenario_sensitivity": by_scenario,
        "building_sensitivity": building_summary,
        "sources": {
            "road_geometry": "research/gis-005/products/roads/maine-e911-pilot01-roads.geojson",
            "primary_aoi": "research/gis-005/products/aoi/primary-aoi.geojson",
            "road_exposure": "research/sci-002-extension-v/results/aoi-wide-exposure-comparison.json",
            "building_inventory": "research/sci-002-extension-vi/results/aoi-infrastructure-exposure.json",
        },
        "restrictions": [
            "Scenario exposure is a static terrain intersection, not an observed closure or flood extent.",
            "Camp Ellis and Portland vertical references are not transferred.",
            "No production or notification decision is changed.",
        ],
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
