#!/usr/bin/env python3
"""Derive transparent geometry-only context from surveyed shoreline segments.

The result is a segment bearing, not a shoreline normal, wave approach angle,
exposure coefficient, refraction calculation, or local hazard estimate.
"""
from __future__ import annotations

import json
import math
from pathlib import Path


def bearing_deg(start: list[float], end: list[float]) -> float | None:
    if not isinstance(start, list) or not isinstance(end, list) or len(start) < 2 or len(end) < 2:
        return None
    try:
        lon1, lat1, lon2, lat2 = map(float, (start[0], start[1], end[0], end[1]))
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(value) for value in (lon1, lat1, lon2, lat2)):
        return None
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_lon = math.radians(lon2 - lon1)
    x = math.sin(delta_lon) * math.cos(phi2)
    y = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(delta_lon)
    if abs(x) < 1e-12 and abs(y) < 1e-12:
        return None
    return round((math.degrees(math.atan2(x, y)) + 360) % 360, 1)


def load(path: Path) -> dict:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return {"status": "unavailable", "segments": [], "reason": "surveyed shoreline layer is missing or malformed"}
    if not isinstance(document, dict) or document.get("type") != "FeatureCollection" or not isinstance(document.get("features"), list):
        return {"status": "unavailable", "segments": [], "reason": "surveyed shoreline layer is not a FeatureCollection"}
    segments = []
    for feature in document["features"]:
        geometry = feature.get("geometry") if isinstance(feature, dict) else None
        properties = feature.get("properties") if isinstance(feature, dict) else None
        coordinates = geometry.get("coordinates") if isinstance(geometry, dict) else None
        if not isinstance(coordinates, list) or geometry.get("type") != "LineString" or len(coordinates) < 2 or not isinstance(properties, dict):
            continue
        bearing = bearing_deg(coordinates[0], coordinates[-1])
        if bearing is None:
            continue
        segments.append({
            "name": str(properties.get("Beach_Name") or "Surveyed shoreline"),
            "survey_year": properties.get("Survey_Year"),
            "survey_date": properties.get("Survey_Date"),
            "shore_type": properties.get("Shore_Type"),
            "bearing_deg": bearing,
            "source_feature_id": feature.get("id"),
            "interpretation": "Approximate endpoint bearing of a surveyed historical segment; not a shoreline normal, wave approach angle, exposure coefficient, or hazard estimate.",
        })
    if not segments:
        return {"status": "unavailable", "segments": [], "reason": "surveyed shoreline layer contains no valid LineString segments"}
    return {"status": "available", "segments": segments, "method": "Endpoint bearing on EPSG:4326 geometry; no wave transformation is calculated."}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    print(json.dumps(load(parser.parse_args().path), indent=2))
