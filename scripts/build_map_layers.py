#!/usr/bin/env python3
"""Validate optional GeoJSON coastal context layers before map display.

This is a contract and attribution gate, not a hazard model.  Historical MGS
shoreline proxies, official warning polygons, modeled areas and observed
impacts retain separate roles and can never be silently relabeled.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"historical_shoreline_proxy", "official_warning_polygon", "modeled_hazard_area", "observed_impact"}
FORBIDDEN = {"hazard_score", "exposure_score", "flood_depth", "runup", "breaking_wave_height"}


def finite(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def coordinate_count(coords):
    if isinstance(coords, (list, tuple)):
        if len(coords) == 2 and all(finite(value) is not None for value in coords):
            return 1, [(float(coords[0]), float(coords[1]))]
        total = 0
        points = []
        for child in coords:
            count, nested = coordinate_count(child)
            total += count
            points.extend(nested)
        return total, points
    return 0, []


def validate_geometry(geometry, max_vertices=50000):
    if not isinstance(geometry, dict) or geometry.get("type") not in {"Point", "LineString", "MultiLineString", "Polygon", "MultiPolygon"}:
        return None, "unsupported geometry type"
    count, points = coordinate_count(geometry.get("coordinates"))
    if not points:
        return None, "geometry has no finite coordinates"
    if count > max_vertices:
        return None, "geometry exceeds vertex budget"
    if any(lon < -71 or lon > -69 or lat < 42 or lat > 45 for lon, lat in points):
        return None, "geometry is outside the Southern Maine scope"
    return {"type": geometry["type"], "vertex_count": count}, None


def validate(document, source_id, source_role, source_url, rights_status="public_reference", max_features=1000, max_vertices=50000, max_bytes=2 * 1024 * 1024):
    if source_role not in ROLES:
        return {"status": "invalid", "reason": "source role is unsupported"}
    if not isinstance(source_url, str) or not source_url.startswith("https://"):
        return {"status": "invalid", "reason": "source URL must be HTTPS"}
    if rights_status not in {"public_reference", "link_only", "terms_unverified"}:
        return {"status": "invalid", "reason": "rights status is unsupported"}
    encoded = json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8") if isinstance(document, (dict, list)) else b""
    if len(encoded) > max_bytes:
        return {"status": "invalid", "reason": "layer exceeds byte budget"}
    if not isinstance(document, dict) or document.get("type") != "FeatureCollection" or not isinstance(document.get("features"), list):
        return {"status": "invalid", "reason": "GeoJSON FeatureCollection is required"}
    features = document["features"]
    if len(features) > max_features:
        return {"status": "invalid", "reason": "layer exceeds feature budget"}
    ids = set(); total_vertices = 0; geometry_types = set()
    for feature in features:
        if not isinstance(feature, dict) or feature.get("type") != "Feature" or feature.get("id") in ids:
            return {"status": "invalid", "reason": "feature is malformed or duplicated"}
        feature_id = feature.get("id")
        if not isinstance(feature_id, (str, int)):
            return {"status": "invalid", "reason": "feature id is required"}
        ids.add(feature_id)
        geometry, error = validate_geometry(feature.get("geometry"), max_vertices=max_vertices)
        if error:
            return {"status": "invalid", "reason": error}
        total_vertices += geometry["vertex_count"]
        geometry_types.add(geometry["type"])
        properties = feature.get("properties") if isinstance(feature.get("properties"), dict) else {}
        keys = {str(key).lower() for key in properties}
        if keys & FORBIDDEN:
            return {"status": "invalid", "reason": "feature contains unsupported hazard precision"}
    if total_vertices > max_vertices:
        return {"status": "invalid", "reason": "layer exceeds total vertex budget"}
    return {
        "status": "available" if features else "empty",
        "schema_version": 1,
        "source_id": source_id,
        "source_role": source_role,
        "source_url": source_url,
        "rights_status": rights_status,
        "crs": "EPSG:4326 GeoJSON coordinates",
        "feature_count": len(features),
        "vertex_count": total_vertices,
        "geometry_types": sorted(geometry_types),
        "display_semantics": {"historical_shoreline_proxy": "Historical geometry only; not current shoreline, erosion rate or inundation.", "official_warning_polygon": "Official warning/alert geometry only; not modeled exposure.", "modeled_hazard_area": "Modeled layer only when source and model identity are retained.", "observed_impact": "Observed or reported impact geometry only; not a forecast."}[source_role],
        "limitations": "Map layers communicate geographic relationships and provenance. They do not assign beach scores, property flood depth, runup or exposure.",
    }


def load(path: Path, **kwargs):
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"status": "unavailable", "reason": "layer source is missing"}
    except (OSError, json.JSONDecodeError):
        return {"status": "unavailable", "reason": "layer source is malformed"}
    return validate(document, **kwargs)
