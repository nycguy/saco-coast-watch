#!/usr/bin/env python3
"""Validate and query a compact, provenance-first historical event library."""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

UTC = dt.timezone.utc
ROLES = {"observed", "official_report", "official_forecast", "news", "anecdote", "reconstruction"}
STATION = "8418150"


def parse_time(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def iso(value):
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def finite(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def validate_evidence(item):
    if not isinstance(item, dict):
        return False, "evidence is not an object"
    if item.get("role") not in ROLES:
        return False, "evidence role is unsupported"
    if not isinstance(item.get("url"), str) or not item["url"].startswith("https://"):
        return False, "evidence URL is missing or not HTTPS"
    if not isinstance(item.get("claim"), str) or not item["claim"].strip():
        return False, "evidence claim is missing"
    if not isinstance(item.get("limitations"), list) or not item["limitations"]:
        return False, "evidence limitations are required"
    if item.get("source_hash") is not None and (not isinstance(item["source_hash"], str) or len(item["source_hash"]) != 64):
        return False, "source hash must be a SHA-256 string"
    if item.get("source_hash") is None and item.get("hash_status") not in {"not_captured", "not_retained"}:
        return False, "missing source hash must be explicitly qualified"
    return True, None


def validate_event(event):
    if not isinstance(event, dict):
        return False, "event is not an object"
    required = ("schema_version", "id", "name", "start_at", "end_at", "lifecycle", "locations", "hazards", "evidence", "capture_completeness", "revision")
    if any(key not in event for key in required):
        return False, "required event field missing"
    if event.get("schema_version") != 1 or not isinstance(event.get("id"), str) or not event["id"]:
        return False, "event identity/schema invalid"
    start, end = parse_time(event.get("start_at")), parse_time(event.get("end_at"))
    if not start or not end or end < start:
        return False, "event window invalid"
    if event.get("lifecycle") not in {"candidate", "active", "concluded", "reviewed", "corrected"}:
        return False, "event lifecycle invalid"
    if not isinstance(event.get("locations"), list) or not event["locations"] or not all(isinstance(x, str) for x in event["locations"]):
        return False, "event locations invalid"
    if not isinstance(event.get("hazards"), list) or not event["hazards"]:
        return False, "event hazards invalid"
    if not isinstance(event.get("evidence"), list) or not event["evidence"]:
        return False, "event evidence missing"
    for item in event["evidence"]:
        valid, reason = validate_evidence(item)
        if not valid:
            return False, reason
    metric = event.get("portland_observed_peak")
    if metric is not None:
        if not isinstance(metric, dict) or metric.get("station") != STATION or metric.get("vertical_datum") != "MLLW":
            return False, "Portland metric station/datum identity invalid"
        value = finite(metric.get("value_ft"))
        if value is None or value < -10 or value > 40 or not parse_time(metric.get("valid_at")):
            return False, "Portland metric value/time invalid"
        if not any(item.get("role") == "observed" for item in event["evidence"]):
            return False, "observed metric requires observed evidence"
    return True, None


def load_events(path: Path) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"schema_version": 1, "status": "unavailable", "reason": "historical library source missing", "events": []}
    except (OSError, json.JSONDecodeError):
        return {"schema_version": 1, "status": "unavailable", "reason": "historical library source malformed", "events": []}
    events = payload.get("events") if isinstance(payload, dict) else payload
    if not isinstance(events, list):
        return {"schema_version": 1, "status": "unavailable", "reason": "historical library events are not a list", "events": []}
    valid, rejected, seen = [], [], set()
    for event in events:
        ok, reason = validate_event(event)
        if not ok:
            rejected.append(reason)
            continue
        if event["id"] in seen:
            rejected.append("duplicate event id")
            continue
        seen.add(event["id"])
        valid.append(event)
    return {
        "schema_version": 1,
        "status": "available" if valid else "unavailable",
        "reason": None if valid else "no valid historical event records",
        "events": sorted(valid, key=lambda item: item["start_at"]),
        "rejected": rejected,
        "limitations": "Historical records retain evidence roles and completeness. They do not establish local beach depths or reconstruct missing forecasts.",
    }


def search_events(library: dict, query: str = "", location: str = "", hazard: str = "", role: str = "") -> list[dict]:
    query, location, hazard, role = (str(value or "").strip().lower() for value in (query, location, hazard, role))
    result = []
    for event in library.get("events") or []:
        haystack = " ".join([event.get("name", ""), *event.get("locations", []), *event.get("hazards", [])]).lower()
        roles = {item.get("role") for item in event.get("evidence", [])}
        if query and query not in haystack:
            continue
        if location and not any(location in value.lower() for value in event.get("locations", [])):
            continue
        if hazard and not any(hazard in value.lower() for value in event.get("hazards", [])):
            continue
        if role and role not in roles:
            continue
        result.append(event)
    return result


def compare_portland_peak(current_value, library: dict) -> dict:
    value = finite(current_value)
    if value is None:
        return {"status": "unavailable", "reason": "No comparable Portland forecast value was supplied", "comparisons": []}
    comparisons = []
    for event in library.get("events") or []:
        metric = event.get("portland_observed_peak") or {}
        observed = finite(metric.get("value_ft"))
        if observed is None or metric.get("station") != STATION or metric.get("vertical_datum") != "MLLW":
            comparisons.append({"event_id": event.get("id"), "status": "not_comparable", "reason": "No same-station Portland MLLW observation is retained"})
            continue
        comparisons.append({"event_id": event.get("id"), "status": "comparable", "current_ft_mllw": round(value, 2), "observed_ft_mllw": round(observed, 2), "delta_ft": round(value - observed, 2), "basis": "Portland gauge forecast versus retained Portland gauge observation; not a local beach impact comparison."})
    return {"status": "available", "comparisons": comparisons}
