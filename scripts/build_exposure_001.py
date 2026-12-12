#!/usr/bin/env python3
"""Build a compact, provenance-first MaineDOT coastal asset inventory."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any


def read_features(path: Path) -> list[dict[str, Any]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    return document.get("features", [])


def finite_coords(value: Any) -> bool:
    if isinstance(value, (int, float)):
        return math.isfinite(value)
    if isinstance(value, list):
        return bool(value) and all(finite_coords(item) for item in value)
    return False


def normalize(feature: dict[str, Any], source_id: str, category: str) -> dict[str, Any]:
    props = feature.get("properties") or {}
    if category == "bridge":
        source_record_id = str(props.get("brdgno") or props.get("OBJECTID"))
        asset_id = f"mainedot:bridge:{source_record_id}"
        attrs = {key: props.get(key) for key in ["brdgno", "brdg_name", "facility", "featint", "yearbuilt", "length", "owner_desc", "off_system", "link_id"]}
        road_link_id = props.get("link_id")
    elif category == "large_culvert":
        source_record_id = str(props.get("asset_sys_id") or props.get("OBJECTID"))
        asset_id = f"mainedot:large-culvert:{source_record_id}"
        attrs = {key: props.get(key) for key in ["asset_sys_id", "begin_town", "route", "barrel_structure_type", "spans", "span_width", "length", "verification_status", "modified_date"]}
        road_link_id = None
    else:
        source_record_id = str(props.get("ASSET_SYS_ID") or props.get("OBJECTID"))
        asset_id = f"mainedot:cross-culvert:{source_record_id}"
        attrs = {key: props.get(key) for key in ["ASSET_SYS_ID", "ELEMENTID", "BEGIN_TOWN", "ROUTE", "BARREL_STRUCTURE_TYPE", "SPANS", "SPAN_WIDTH", "LENGTH", "VERIFICATION_STATUS", "MODIFIED_DATE", "LINK_ID"]}
        road_link_id = props.get("LINK_ID")
    return {
        "type": "Feature",
        "geometry": feature.get("geometry"),
        "properties": {
            "asset_id": asset_id,
            "source_id": source_id,
            "source_record_id": source_record_id,
            "asset_category": category,
            "record_role": "public_inventory_record",
            "ownership_status": "not_inferred",
            "current_status": "not_inferred",
            "condition_status": "not_inferred",
            "road_link_id": road_link_id,
            "source_attributes": attrs,
        },
    }


def compact_road(feature: dict[str, Any]) -> dict[str, Any]:
    props = feature.get("properties") or {}
    source_record_id = str(props.get("OBJECTID"))
    return {
        "type": "Feature",
        "geometry": feature.get("geometry"),
        "properties": {
            "asset_id": f"mainedot:road:{source_record_id}",
            "source_id": "SRC-MAINEDOT-PUBLIC-ROADS",
            "source_record_id": source_record_id,
            "asset_category": "public_road_context",
            "record_role": "public_inventory_record",
            "ownership_status": "source_jurisdiction_label_only",
            "current_status": "not_inferred",
            "road_link_id": props.get("link_id"),
            "source_attributes": {key: props.get(key) for key in ["OBJECTID", "link_id", "segment_id", "strtname", "townname", "jurisdictn", "fedfunccls", "num_lanes", "surfc_type", "dot_region_name"]},
        },
    }


def validate_features(features: list[dict[str, Any]]) -> dict[str, Any]:
    ids = [feature.get("properties", {}).get("asset_id") for feature in features]
    geometry_missing = [asset_id for asset_id, feature in zip(ids, features) if not feature.get("geometry")]
    invalid_geometry = [asset_id for asset_id, feature in zip(ids, features) if feature.get("geometry") and not finite_coords(feature["geometry"].get("coordinates"))]
    duplicate_ids = sorted({asset_id for asset_id in ids if ids.count(asset_id) > 1})
    return {"feature_count": len(features), "geometry_missing": geometry_missing, "invalid_geometry": invalid_geometry, "duplicate_asset_ids": duplicate_ids, "valid": not (geometry_missing or invalid_geometry or duplicate_ids)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    root, out = args.input_root, args.output_root
    out.mkdir(parents=True, exist_ok=True)
    specs = [
        ("mainedot-bridges.geojson", "SRC-MAINEDOT-BRIDGES", "bridge"),
        ("mainedot-large-culverts.geojson", "SRC-MAINEDOT-LARGE-CULVERTS", "large_culvert"),
        ("mainedot-cross-culverts.geojson", "SRC-MAINEDOT-CROSS-CULVERTS", "cross_culvert"),
    ]
    assets: list[dict[str, Any]] = []
    source_manifest: list[dict[str, Any]] = []
    for filename, source_id, category in specs:
        path = root / filename
        features = read_features(path)
        assets.extend(normalize(feature, source_id, category) for feature in features)
        source_manifest.append({"source_id": source_id, "file": filename, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "records": len(features), "url": "https://gis.maine.gov/mapservices/rest/services/dot/MaineDOT_OpenData/MapServer"})
    roads: list[dict[str, Any]] = []
    road_paths = sorted(root.glob("mainedot-public-roads-*.geojson"), key=lambda path: int(path.stem.rsplit("-", 1)[-1]))
    for path in road_paths:
        features = read_features(path)
        roads.extend(compact_road(feature) for feature in features)
        source_manifest.append({"source_id": "SRC-MAINEDOT-PUBLIC-ROADS", "file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "records": len(features), "url": "https://gis.maine.gov/mapservices/rest/services/dot/MaineDOT_OpenData/MapServer/52"})
    asset_validation = validate_features(assets)
    road_validation = validate_features(roads)
    if not asset_validation["valid"] or not road_validation["valid"]:
        raise SystemExit(json.dumps({"assets": asset_validation, "roads": road_validation}))
    joined = []
    road_links: dict[str, list[str]] = {}
    for road in roads:
        road_link = road["properties"].get("road_link_id")
        if road_link is not None:
            road_links.setdefault(str(road_link), []).append(road["properties"]["source_record_id"])
    for feature in assets:
        link_id = feature["properties"].get("road_link_id")
        if link_id is not None and str(link_id) in road_links:
            for road_id in road_links[str(link_id)]:
                joined.append({"asset_id": feature["properties"]["asset_id"], "road_source_record_id": road_id, "join_type": "exact_source_link_id", "join_status": "qualified"})
    catalog = {"type": "FeatureCollection", "name": "SacoCast EXPOSURE-001 public coastal assets", "crs": {"type": "name", "properties": {"name": "EPSG:4326"}}, "features": assets}
    road_context = {"type": "FeatureCollection", "name": "SacoCast EXPOSURE-001 MaineDOT public road context", "crs": {"type": "name", "properties": {"name": "EPSG:4326"}}, "features": roads}
    (out / "public-coastal-assets.geojson").write_text(json.dumps(catalog, separators=(",", ":")) + "\n", encoding="utf-8")
    (out / "public-roads-context.geojson").write_text(json.dumps(road_context, separators=(",", ":")) + "\n", encoding="utf-8")
    audit = {
        "schema_version": 1,
        "assignment_id": "EXPOSURE-001",
        "study_extent": {"west": -70.50, "south": 43.40, "east": -70.25, "north": 43.60, "crs": "EPSG:4326", "selection": "MaineDOT OpenData features intersecting Saco Bay bounding envelope"},
        "asset_count": len(assets),
        "road_context_count": len(roads),
        "asset_category_counts": {category: sum(1 for feature in assets if feature["properties"]["asset_category"] == category) for category in ["bridge", "large_culvert", "cross_culvert"]},
        "exact_link_joins": joined,
        "exact_link_join_count": len(joined),
        "source_manifest": source_manifest,
        "validation": {"assets": asset_validation, "roads": road_validation},
        "interpretation_limits": [
            "Inventory presence does not establish ownership, current condition, capacity, flood status, closure, safety or damage.",
            "Road context is not an exposure or risk score.",
            "Exact link-ID joins are retained as source relationships; no proximity join was promoted to an observed impact.",
            "Source-native inspection and condition attributes are retained only as source attributes and are not interpreted by this product."
        ]
    }
    (out / "EXPOSURE-001-COVERAGE-AUDIT.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"assets": len(assets), "roads": len(roads), "exact_link_joins": len(joined)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
