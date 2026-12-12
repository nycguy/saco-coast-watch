#!/usr/bin/env python3
"""Validate the GIS-005 compact package and emit a deterministic artifact manifest."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = ROOT / "products"
MANIFEST = ROOT / "artifact-manifest.json"

GEOJSON = {
    "aoi/primary-aoi.geojson": "EPSG:26919",
    "aoi/computational-domain.geojson": "EPSG:26919",
    "aoi/land-exposure-area.geojson": "EPSG:26919",
    "terrain/coverage-masks.geojson": "EPSG:26919",
    "roads/road-low-points-pilot01-native-1m.geojson": "EPSG:26919",
    "roads/maine-e911-pilot01-roads.geojson": "EPSG:26919",
    "water/usgs_3dhp_waterbody.geojson": "EPSG:26919",
    "water/usgs_3dhp_flowline.geojson": "EPSG:26919",
    "chart/noaa_enc_harbour_depth_areas.geojson": "EPSG:4326",
    "chart/noaa_enc_harbour_depth_contours.geojson": "EPSG:4326",
    "chart/noaa_enc_harbour_soundings.geojson": "EPSG:4326",
    "chart/noaa_enc_harbour_shoreline_construction_area.geojson": "EPSG:4326",
}


def read_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def crs_name(doc: dict) -> str | None:
    value = doc.get("crs", {}).get("properties", {}).get("name")
    return value if isinstance(value, str) else None


def walk_coords(value):
    if isinstance(value, (list, tuple)):
        if len(value) >= 2 and all(isinstance(v, (int, float)) for v in value[:2]):
            yield value
        else:
            for child in value:
                yield from walk_coords(child)


def validate_geojson(relative: str, expected_crs: str) -> int:
    path = PRODUCTS / relative
    doc = read_json(path)
    assert doc.get("type") == "FeatureCollection", f"{relative}: not a FeatureCollection"
    actual = crs_name(doc)
    assert actual == expected_crs, f"{relative}: CRS {actual!r}, expected {expected_crs}"
    features = doc.get("features")
    assert isinstance(features, list), f"{relative}: features missing"
    for feature in features:
        assert feature.get("type") == "Feature", f"{relative}: invalid feature"
        geometry = feature.get("geometry")
        assert geometry and geometry.get("type") != "GeometryCollection", f"{relative}: missing geometry"
        coords = list(walk_coords(geometry.get("coordinates")))
        assert coords, f"{relative}: empty geometry"
        for coordinate in coords:
            assert all(math.isfinite(float(v)) for v in coordinate[:2]), f"{relative}: non-finite coordinate"
    return len(features)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build() -> dict:
    for relative, expected_crs in GEOJSON.items():
        validate_geojson(relative, expected_crs)

    terrain = read_json(PRODUCTS / "terrain/saco-pilot-01-terrain-1m-metadata.json")
    assert terrain["crs"] == "EPSG:26919"
    assert terrain["shape"]["resolution_m"] == 1
    assert "NAVD88" in terrain["vertical_reference"]
    assert terrain["valid_cells"] > 0

    roads = read_json(PRODUCTS / "elevation/road-elevation-profiles.json")
    assert len(roads["profiles"]) == 156
    assert all(profile["valid_sample_count"] > 0 for profile in roads["profiles"])
    assert all("terrain sample only" in profile["interpretation"] for profile in roads["profiles"])

    scenarios = read_json(PRODUCTS / "scenarios/scenario-summary-six-inch.json")
    levels = scenarios["levels"]
    assert len(levels) == 15
    assert all(level["interpretation"].startswith("hypothetical static") for level in levels)
    assert all(level["combined_connected_land_cells"] >= 0 for level in levels)
    assert scenarios["increment_m"] == 0.1524

    gate = read_json(PRODUCTS / "provenance/dynamic-model-gate.json")
    assert gate["release_gate_passed"] is False

    artifacts = []
    for path in sorted(PRODUCTS.rglob("*")):
        if path.is_file():
            artifacts.append({
                "path": str(path.relative_to(ROOT)),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })
    result = {
        "schema_version": 1,
        "assignment_id": "GIS-005",
        "product_status": "validated_compact_research_derivatives",
        "study_crs": "EPSG:26919",
        "vertical_policy": "terrain/elevation/connectivity use NAVD88 labels; NOAA ENC chart values retain native chart datum",
        "artifact_count": len(artifacts),
        "total_bytes": sum(item["bytes"] for item in artifacts),
        "largest_artifact_bytes": max(item["bytes"] for item in artifacts),
        "artifacts": artifacts,
    }
    MANIFEST.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    result = build()
    print(f"validated {result['artifact_count']} artifacts ({result['total_bytes']} bytes)")
