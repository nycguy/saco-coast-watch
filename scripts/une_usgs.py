#!/usr/bin/env python3
"""Fail-closed parser contract for the USGS Camp Ellis monitoring site.

The adapter preserves USGS-native variable codes, units, qualifiers, datum
metadata and timestamps. It never maps a Camp Ellis value onto Portland flood
thresholds and does not claim availability when the source response is absent.
"""
from __future__ import annotations

import datetime as dt

SITE_ID = "432742070225401"
DEFAULT_URL = "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=432742070225401&siteStatus=all"
UTC = dt.timezone.utc


def parse_time(value: str) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def unavailable(reason: str, *, source_url: str = DEFAULT_URL) -> dict:
    return {"schema_version": 1, "status": "unavailable", "site_id": SITE_ID, "source_url": source_url, "observations": [], "parameters": [], "site_metadata": {}, "datum": None, "reason": reason, "thresholds": {"status": "unavailable", "portland_thresholds_applied": False}}


def parse_nwis_json(payload: dict, *, source_url: str = DEFAULT_URL) -> dict:
    if not isinstance(payload, dict):
        return unavailable("USGS response is not an object", source_url=source_url)
    series = payload.get("value", {}).get("timeSeries") if isinstance(payload.get("value"), dict) else None
    if not isinstance(series, list):
        return unavailable("USGS response has no timeSeries", source_url=source_url)
    observations = []
    seen = set()
    parameters = []
    site_metadata = {}
    for item in series:
        source_info = item.get("sourceInfo") or {}
        codes = source_info.get("siteCode") or []
        if not any(str(code.get("value")) == SITE_ID for code in codes if isinstance(code, dict)):
            return unavailable("USGS site identity mismatch", source_url=source_url)
        site_metadata = {
            "site_name": source_info.get("siteName"),
            "geo_location": source_info.get("geoLocation"),
            "site_property": source_info.get("siteProperty"),
        }
        variable = item.get("variable") or {}
        code = variable.get("variableCode") or []
        variable_code = next((str(entry.get("value")) for entry in code if isinstance(entry, dict) and entry.get("value") is not None), None)
        unit = (variable.get("unit") or {}).get("unitCode")
        if not variable_code:
            return unavailable("USGS response is missing native variable identity", source_url=source_url)
        if not isinstance(unit, str) or not unit.strip():
            return unavailable("USGS response is missing native unit identity", source_url=source_url)
        parameter = {"variable_code": variable_code, "unit": unit, "name": variable.get("variableName"), "datum": variable.get("options", {}).get("option") if isinstance(variable.get("options"), dict) else None}
        parameters.append(parameter)
        value_groups = item.get("values") if isinstance(item.get("values"), list) else []
        rows = value_groups[0].get("value", []) if value_groups and isinstance(value_groups[0], dict) else []
        for row in rows:
            observed_at = parse_time(row.get("dateTime")) if isinstance(row, dict) else None
            if not observed_at:
                continue
            observation_key = (variable_code, observed_at)
            if observation_key in seen:
                continue
            seen.add(observation_key)
            raw = row.get("value")
            try:
                normalized = None if raw in (None, "", "Ice") else float(raw)
            except (TypeError, ValueError):
                normalized = None
            observations.append({"site_id": SITE_ID, "variable_code": variable_code, "unit": unit, "observed_at": observed_at, "native_value": raw, "normalized_value": normalized, "qualifiers": row.get("qualifiers", [])})
    if not observations:
        return unavailable("USGS response has no valid site observations", source_url=source_url)
    return {"schema_version": 1, "status": "available", "site_id": SITE_ID, "source_url": source_url, "observations": observations, "parameters": parameters, "site_metadata": site_metadata, "datum": None, "reason": None, "thresholds": {"status": "unavailable", "portland_thresholds_applied": False}}


def parse_ogc_json(payload: dict, *, source_url: str) -> dict:
    """Parse a bounded USGS OGC continuous-values GeoJSON response."""
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection":
        return unavailable("USGS OGC response is not a FeatureCollection", source_url=source_url)
    features = payload.get("features")
    if not isinstance(features, list):
        return unavailable("USGS OGC response has no features", source_url=source_url)
    observations = []
    site_metadata = {}
    parameter_keys = set()
    for feature in features:
        if not isinstance(feature, dict) or not isinstance(feature.get("properties"), dict):
            continue
        properties = feature["properties"]
        location = str(properties.get("monitoring_location_id", ""))
        if location not in {SITE_ID, "USGS-" + SITE_ID}:
            return unavailable("USGS OGC monitoring location mismatch", source_url=source_url)
        code = properties.get("parameter_code")
        unit = properties.get("unit_of_measure")
        stamp = parse_time(properties.get("time"))
        if not code or not isinstance(unit, str) or not unit.strip() or not stamp:
            continue
        try:
            normalized = None if properties.get("value") in (None, "", "Ice") else float(properties["value"])
        except (TypeError, ValueError):
            normalized = None
        geometry = feature.get("geometry") if isinstance(feature.get("geometry"), dict) else {}
        coordinates = geometry.get("coordinates") if isinstance(geometry.get("coordinates"), list) else None
        if coordinates and len(coordinates) >= 2:
            site_metadata["coordinates"] = {"longitude": coordinates[0], "latitude": coordinates[1], "crs": "OGC:CRS84"}
        key = (str(code), stamp)
        if key in parameter_keys:
            continue
        parameter_keys.add(key)
        approval = properties.get("approval_status") or "unknown"
        observations.append({
            "site_id": SITE_ID,
            "variable_code": str(code),
            "statistic_id": properties.get("statistic_id"),
            "time_series_id": properties.get("time_series_id"),
            "unit": unit,
            "observed_at": stamp,
            "native_value": properties.get("value"),
            "normalized_value": normalized,
            "approval_status": approval,
            "qualified": approval == "Approved" and normalized is not None,
            "qualifier": properties.get("qualifier"),
        })
    if not observations:
        return unavailable("USGS OGC response has no valid Camp Ellis observations", source_url=source_url)
    parameters = sorted({(item["variable_code"], item["unit"]) for item in observations})
    return {
        "schema_version": 1,
        "status": "available",
        "site_id": SITE_ID,
        "source_url": source_url,
        "observations": observations,
        "parameters": [{"variable_code": code, "unit": unit} for code, unit in parameters],
        "site_metadata": site_metadata,
        "datum": None,
        "reason": None,
        "thresholds": {"status": "unavailable", "portland_thresholds_applied": False},
        "limitations": ["USGS OGC approval status is preserved; provisional values are not promoted to approved/qualified observations.", "No Camp Ellis flood threshold is inferred."]
    }
