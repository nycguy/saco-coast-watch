#!/usr/bin/env python3
"""Recompute the public building-footprint/AOI geometry audit.

This intentionally validates geometry and source vulnerability attributes only.
It does not infer depth, damage, occupancy, criticality, or operational impact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from shapely.geometry import shape
from shapely.ops import unary_union


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--buildings", type=Path, required=True)
    parser.add_argument("--aoi", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    buildings = read(args.buildings)
    aoi_features = read(args.aoi)["features"]
    if len(aoi_features) != 1:
        raise AssertionError("expected one AOI feature")
    aoi = shape(aoi_features[0]["geometry"])
    if not aoi.is_valid:
        raise AssertionError("AOI geometry is invalid")
    exact = []
    invalid = 0
    score_counts = Counter()
    area_by_score = Counter()
    for feature in buildings["features"]:
        geom = shape(feature["geometry"])
        invalid += not geom.is_valid
        if geom.is_valid and geom.intersects(aoi):
            clipped = geom.intersection(aoi)
            if not clipped.is_empty:
                props = feature.get("properties", {})
                score = str(props.get("VA_Score"))
                exact.append(clipped)
                score_counts[score] += 1
                area_by_score[score] += clipped.area
    union = unary_union(exact) if exact else None
    result = {
        "schema_version": 1,
        "status": "independent_public_geometry_recomputed",
        "source": {
            "building_feature_count": len(buildings["features"]),
            "building_response_bytes": args.buildings.stat().st_size,
            "building_response_sha256": sha256(args.buildings),
            "aoi_response_bytes": args.aoi.stat().st_size,
            "aoi_response_sha256": sha256(args.aoi),
            "crs": buildings.get("crs", {}).get("properties", {}).get("name"),
        },
        "geometry": {
            "exact_aoi_features": len(exact),
            "exact_aoi_intersected_area_m2": round(sum(g.area for g in exact), 6),
            "union_area_m2": round(union.area if union else 0.0, 6),
            "overlap_residual_m2": round(sum(g.area for g in exact) - (union.area if union else 0.0), 12),
            "invalid_source_geometries": int(invalid),
        },
        "source_score_distribution": dict(sorted(score_counts.items())),
        "source_score_area_m2": {k: round(v, 6) for k, v in sorted(area_by_score.items())},
        "interpretation": "Source geometry and VA_Score only. Scenario polygons were not regenerated from compact counts; no flood depth, damage, occupancy, closure, or safety inference is supported.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
