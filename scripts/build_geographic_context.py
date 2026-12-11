#!/usr/bin/env python3
"""Build bounded authoritative geographic context for the platform.

The publication contains a historical MGS shoreline proxy, an NWS marine-zone
polygon, coarse public station references, and beach comparison notes. It does
not turn geometry into wave exposure, erosion, runup, or inundation.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
MAX_BYTES = 2 * 1024 * 1024
ZONE_URL = "https://api.weather.gov/zones/marine/ANZ154"
MGS_URL = "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer"

BEACHES = [
    ("camp-ellis", "Camp Ellis", "Saco Bay", "unavailable", "No verified public reference geometry is published in the inherited registry."),
    ("ferry-beach", "Ferry Beach", "Saco Bay", "unavailable", "Management reference point only; shoreline orientation is not independently established."),
    ("bay-view", "Bay View", "Saco Bay", "unavailable", "Management reference point only; shoreline orientation is not independently established."),
    ("kinney-shores", "Kinney Shores", "Saco Bay", "unavailable", "Management reference point only; shoreline orientation is not independently established."),
    ("ocean-park", "Ocean Park", "Old Orchard Beach", "unavailable", "Management reference point only; shoreline orientation is not independently established."),
    ("old-orchard-beach", "Old Orchard Beach", "Old Orchard Beach", "available_from_proxy", "MGS historical shoreline proxy exists nearby; geometry is historical and not current exposure."),
    ("pine-point", "Pine Point", "Scarborough", "available_from_proxy", "MGS historical shoreline proxy exists; estuarine setting and geometry do not validate wave exposure."),
    ("scarborough-beach", "Scarborough Beach", "Scarborough", "unavailable", "No bounded authoritative beach-specific shoreline subset captured in this package."),
    ("higgins-beach", "Higgins Beach", "Scarborough", "unavailable", "No bounded authoritative beach-specific shoreline subset captured in this package."),
    ("hampton-beach", "Hampton Beach", "New Hampshire Seacoast", "unavailable", "No bounded authoritative beach-specific shoreline subset captured in this package."),
]


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def get_json(url: str) -> tuple[dict, str]:
    request = Request(url, headers={"User-Agent": "SacoCast-Campaign-III/1.0 (coastal research; github.com/nycguy/saco-coast-watch)", "Accept": "application/geo+json, application/json"})
    with urlopen(request, timeout=20) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("response exceeded bounded byte cap")
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()


def bearing(feature: dict) -> float | None:
    coordinates = (feature.get("geometry") or {}).get("coordinates") or []
    if (feature.get("geometry") or {}).get("type") != "LineString" or len(coordinates) < 2:
        return None
    first, last = coordinates[0], coordinates[-1]
    try:
        angle = math.degrees(math.atan2(float(last[0]) - float(first[0]), float(last[1]) - float(first[1])))
    except (TypeError, ValueError):
        return None
    return round((angle + 360) % 360, 1)


def build(output: Path, *, offline: bool = False, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(UTC).replace(microsecond=0)
    mgs_path = ROOT / "data/map-layers/mgs-shoreline-saco-bay.geojson"
    mgs = json.loads(mgs_path.read_text(encoding="utf-8"))
    mgs_hash = hashlib.sha256(mgs_path.read_bytes()).hexdigest()
    zone_status = "unavailable"
    zone_hash = None
    zone_document = None
    reason = "offline deterministic build" if offline else None
    if not offline:
        try:
            zone_document, zone_hash = get_json(ZONE_URL)
            if zone_document.get("type") != "Feature" or not zone_document.get("geometry"):
                raise ValueError("marine zone response is not a GeoJSON feature")
            zone_status = "available"
        except Exception as exc:
            reason = type(exc).__name__ + ": " + str(exc)[:160]
    layer_dir = output.parent / "map-layers"
    layer_dir.mkdir(parents=True, exist_ok=True)
    zone_path = layer_dir / "anz154-marine-zone.geojson"
    if zone_document:
        zone_path.write_text(json.dumps({"type": "FeatureCollection", "features": [zone_document]}, indent=2) + "\n", encoding="utf-8")
    elif zone_path.exists():
        zone_path.unlink()
    shoreline_features = []
    for feature in mgs.get("features", []):
        props = feature.get("properties") or {}
        shoreline_features.append({"id": feature.get("id"), "name": props.get("Beach_Name"), "survey_year": props.get("Survey_Year"), "shore_type": props.get("Shore_Type"), "orientation_bearing_deg": bearing(feature), "orientation_status": "geometry-only; not validated wave exposure"})
    stations = [{"id": "coops-portland-8418150", "name": "Portland", "station": "8418150", "coordinates": [-70.2442, 43.6581], "role": "coarse station reference; Portland thresholds scoped here only", "source": "NOAA CO-OPS"}, {"id": "coops-seavey-8419870", "name": "Seavey Island", "station": "8419870", "coordinates": [-70.7411, 43.0797], "role": "coarse estuary reference; not a beach measurement", "source": "NOAA CO-OPS"}]
    document = {"schema_version": 1, "context_id": "coastal-geographic-context-v1", "generated_at": iso(now), "status": "available", "sources": [{"id": "mgs-beach-mapping", "provider": "Maine Geological Survey", "role": "historical shoreline proxy", "url": MGS_URL, "raw_sha256": mgs_hash, "rights_status": "public_reference"}, {"id": "nws-anz154", "provider": "National Weather Service", "role": "official marine-zone reference", "url": ZONE_URL, "raw_sha256": zone_hash, "status": zone_status, "reason": reason}], "layers": {"historical_shorelines": {"status": "available", "path": "map-layers/mgs-shoreline-saco-bay.geojson", "feature_count": len(shoreline_features), "features": shoreline_features, "semantics": "Historical surveyed proxy; not current shoreline, erosion rate, flood extent, or exposure."}, "monitoring_station_references": {"status": "available", "features": stations, "semantics": "Coarse public station context; station observations are not beach observations."}, "marine_zones": {"status": zone_status, "path": "map-layers/anz154-marine-zone.geojson" if zone_status == "available" else None, "zone_id": "ANZ154", "semantics": "Official coastal-water zone reference; not a beach forecast or inundation polygon."}, "coastal_structures": {"status": "unavailable", "reason": "No bounded authoritative structure dataset was captured; no structures are drawn."}}, "beach_comparisons": [{"id": item[0], "name": item[1], "region": item[2], "geometry_status": item[3], "context": item[4], "wave_exposure_status": "not_validated", "bathymetry_status": "unavailable", "historical_impacts_status": "source-linked event narratives only"} for item in BEACHES], "limitations": ["Geometry alignment is descriptive only and is not validated wave exposure.", "No shoreline normal, bathymetry, wave transformation, runup, inundation, property impact, or beach hazard score is derived.", "Missing geographic evidence is unavailable, not a favorable or unfavorable exposure result."]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return document


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "data/geographic-context.json")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    result = build(args.output, offline=args.offline)
    print(json.dumps({"output": str(args.output), "zone_status": result["layers"]["marine_zones"]["status"], "beaches": len(result["beach_comparisons"])}, sort_keys=True))
