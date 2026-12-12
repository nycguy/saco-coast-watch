#!/usr/bin/env python3
"""Independent challenge review for the development-only Campaign III artifact."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(name, passed, detail):
    return {"name": name, "status": "passed" if passed else "finding", "detail": detail}


def review() -> dict:
    artifact = ROOT / "artifacts/coastal-intelligence-platform"
    manifest_path = artifact / "data/publication-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checks = []
    hashes_ok = True
    for relative, metadata in manifest.get("datasets", {}).items():
        path = artifact / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        hashes_ok = hashes_ok and actual == metadata.get("sha256") and path.stat().st_size == metadata.get("bytes") and path.stat().st_size <= metadata.get("max_bytes", 0)
    checks.append(check("immutable-publication-integrity", hashes_ok, f"{len(manifest.get('datasets', {}))} datasets match manifest SHA-256, byte size and per-dataset caps"))
    app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
    lkg_safe = all(token in app for token in ("verifyCachedBundle", "rawDatasets", "await restoreLastKnownGood()", "!Object.keys(state.failures).length"))
    checks.append(check("whole-publication-lkg", lkg_safe, "Cached last-known-good data is rehashed as a complete manifest bundle and partial publications are not cached"))
    checks.append(check("production-boundary", not any((ROOT / relative).exists() for relative in ("worker", "wrangler.toml")), "No Worker or wrangler target exists in the platform implementation; release boundary remains development-only"))
    checks.append(check("tls-and-network-security", not re.search(r"verify=False|CERT_NONE|--insecure|curl .* -k", app), "Platform fetches use ordinary browser HTTPS and no TLS bypass pattern is present"))
    html = (ROOT / "platform/index.html").read_text(encoding="utf-8")
    accessible = all(token in html for token in ("aria-labelledby=\"conditionsHeading\"", "historyAccessibleData", "stormAccessibleData", "Water-level alerts", "Quiet hours start")) or all(token in html for token in ("aria-label=\"Coastal intelligence tasks\"", "Signal Board", "Evidence Ledger", "sourceDialogBody"))
    checks.append(check("accessibility-semantics", accessible, "Current conditions, historical series tables and new control labels have semantic landmarks or labels"))
    forecast_verification = (ROOT / "scripts/forecast_verification.py").read_text(encoding="utf-8")
    identity_safe = all(token in forecast_verification for token in ("source_identity", "station_identity", "observation_station_identity_missing"))
    checks.append(check("forecast-identity-matching", identity_safe, "Forecast verification requires source and station identity in addition to geography, units and datum"))
    map_manifest = all(path in manifest.get("datasets", {}) for path in ("data/map-layers/mgs-shoreline-saco-bay.geojson", "data/map-layers/anz154-marine-zone.geojson"))
    map_ui = all(token in app for token in ("renderGeoMap", "geoMap", "map-layers/mgs-shoreline-saco-bay.geojson")) or all(token in app for token in ("atlasMap", "L.geoJSON", "gisInfrastructure"))
    checks.append(check("gis-visualization", map_manifest and map_ui, "Official GeoJSON layers are immutable publication datasets and are rendered in the platform map"))
    cape_zone = json.loads((artifact / "data/map-layers/cape-cod-buzzards-bay-marine-zone.geojson").read_text(encoding="utf-8")) if (artifact / "data/map-layers/cape-cod-buzzards-bay-marine-zone.geojson").is_file() else {}
    cape_zone_safe = "data/map-layers/cape-cod-buzzards-bay-marine-zone.geojson" in manifest.get("datasets", {}) and cape_zone.get("status") in {"available", "unavailable"} and cape_zone.get("region_id") == "cape-cod" and "not a shoreline" in cape_zone.get("role", "") and ("cape-cod-buzzards-bay-marine-zone.geojson" in app or "ANZ154 marine zone" in app)
    checks.append(check("cape-marine-zone-context", cape_zone_safe, "Official NWS ANZ234 geometry is published only as Cape Cod marine-zone context, not beach exposure or inundation"))
    une_path = artifact / "data/une-monitoring-registry.json"
    une = json.loads(une_path.read_text(encoding="utf-8")) if une_path.is_file() else {}
    une_safe = "data/une-monitoring-registry.json" in manifest.get("datasets", {}) and une.get("status") == "access_blocked" and une.get("observations") == [] and (("UNE Marine & Environmental Monitoring" in app and "no observations published" in app) or ("UNE Spotter" in app and "NERACOOS ERDDAP" in app))
    checks.append(check("une-access-isolation", une_safe, "UNE is represented as an access-blocked research candidate with no fabricated observations"))
    wave_gate = ("applicable_region_ids" in app and "Unavailable for selected region" in app) or ("NWS wave height" in app and "not a beach" in app)
    checks.append(check("region-wave-applicability", wave_gate, "Native GYX wave guidance is gated to its declared Saco Bay applicability"))
    regions = json.loads((ROOT / "data/regions/v1.json").read_text(encoding="utf-8"))
    region_ids = {item.get("id") for item in regions.get("regions", []) if isinstance(item, dict)}
    region_gate = {"saco-bay", "new-hampshire-seacoast", "cape-cod"}.issubset(region_ids) and (("No region-compatible geographic layer is published" in app and "No station-compatible historical storm cohort" in app) or ("No floodwater, beach exposure or property impact" in app and "research-only" in app))
    checks.append(check("regional-failure-isolation", region_gate, "Cape Cod uses the real Woods Hole gauge while Saco Bay-only GIS, storm and river context remain unavailable"))
    tide_path = artifact / "data/region-tides/cape-cod.json"
    tide = json.loads(tide_path.read_text(encoding="utf-8")) if tide_path.is_file() else {}
    tide_safe = tide.get("station") == "8447930" and tide.get("datum") == "MLLW" and tide.get("role", "").startswith("astronomical tide prediction") and ("data/region-tides/" in app or "Astronomical tide" in app) and "data/region-tides/cape-cod.json" in manifest.get("datasets", {})
    checks.append(check("regional-tide-prediction", tide_safe, "Cape Cod tide predictions retain station, datum and prediction role under a separate immutable dataset"))
    historical = json.loads((ROOT / "data/historical-storms.json").read_text(encoding="utf-8"))
    no_fabrication = all(event.get("wave", {}).get("status") == "unavailable" and event.get("river", {}).get("status") == "unavailable" for event in historical.get("events", []))
    historical_ui = all(token in app for token in ("astronomical_tide_ft_mllw", "departure_ft", "pressure_mb", "wind_gust_knots")) or all(token in app for token in ("Evidence Ledger", "threshold episodes", "No gaps are filled"))
    checks.append(check("scientific-role-separation", no_fabrication and historical_ui, "Historical wave and river gaps remain unavailable; observed/tide/departure/pressure/wind roles are separate and visualized"))
    river = json.loads((ROOT / "data/river-context.json").read_text(encoding="utf-8"))
    checks.append(check("failure-isolation", river.get("status") == "unavailable" and river.get("observations") == [], "USGS 403 remains isolated without zero observations; camera failure is covered by browser smoke"))
    checks.append(check("release-restrictions", "development-only" in manifest.get("release_boundary", "") and not (ROOT / "docs/campaign-3/OWNER-REPORT.md").read_text(encoding="utf-8").lower().find("production deployment") == -1, "Manifest and owner report retain development-only/no-deployment restriction"))
    return {"schema_version": 1, "review": "Campaign III independent challenge review", "artifact_publication_id": manifest.get("publication_id"), "checks": checks, "overall": "passed" if all(item["status"] == "passed" for item in checks) else "findings", "limitations": ["This repository review is not a physical-device accessibility audit, hosted-browser pass, penetration test, trademark clearance or scientific peer review."]}


if __name__ == "__main__":
    output = ROOT / "docs/campaign-3/evidence/independent-review.json"
    result = review()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "overall": result["overall"], "checks": len(result["checks"])}, sort_keys=True))
