#!/usr/bin/env python3
"""Validate the provenance-first IMPACT-001 evidence library."""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json"
EVENT_DOSSIERS = ROOT / "research/coastal-impact-evidence/IMPACT-001-EVENT-DOSSIERS.json"
CANDIDATES = ROOT / "research/coastal-impact-evidence/IMPACT-001-CALIBRATION-CANDIDATES.json"
SOURCES = ROOT / "research/coastal-impact-evidence/IMPACT-001-SOURCE-REGISTER.json"

EVENT_IDS = {"impact-2022-12-23", "impact-2024-01-10", "impact-2024-01-13"}
ROLES = {"measured", "reported", "administrative_action", "secondary_context"}
CLAIMS = {"water_level", "native_gage", "road_closure", "infrastructure_damage", "erosion", "official_context", "wave_observation"}
PRECISIONS = {"minute", "hour", "day", "event_window", "month"}
LOCATION_PRECISIONS = {"station", "road_corridor", "named_place", "beach", "regional"}


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        value = value.replace("Z", "+00:00")
        result = dt.datetime.fromisoformat(value)
    except ValueError:
        return None
    return result.astimezone(dt.timezone.utc) if result.tzinfo else None


def finite(value: object) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def valid_url(value: object) -> bool:
    return isinstance(value, str) and value.startswith("https://")


def validate_time(value: object, label: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, dict):
        return [f"{label} must be an object"]
    if not any(parse_time(value.get(key)) for key in ("observed_at", "window_start")):
        errors.append(f"{label} has no parseable UTC time")
    if value.get("window_end") is not None and not parse_time(value["window_end"]):
        errors.append(f"{label}.window_end is invalid")
    if value.get("precision") not in PRECISIONS:
        errors.append(f"{label}.precision is invalid")
    return errors


def validate_location(value: object, label: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, dict):
        return [f"{label} must be an object"]
    if not isinstance(value.get("name"), str) or not value["name"]:
        errors.append(f"{label}.name is required")
    if value.get("location_precision") not in LOCATION_PRECISIONS:
        errors.append(f"{label}.location_precision is invalid")
    lat, lon = value.get("latitude"), value.get("longitude")
    if (lat is None) != (lon is None):
        errors.append(f"{label} latitude/longitude must be both present or both null")
    if lat is not None and (not finite(lat) or not -90 <= float(lat) <= 90):
        errors.append(f"{label}.latitude is invalid")
    if lon is not None and (not finite(lon) or not -180 <= float(lon) <= 180):
        errors.append(f"{label}.longitude is invalid")
    if value.get("uncertainty_m") is not None and (not finite(value["uncertainty_m"]) or float(value["uncertainty_m"]) < 0):
        errors.append(f"{label}.uncertainty_m is invalid")
    return errors


def validate_evidence(item: object, events: set[str]) -> list[str]:
    errors: list[str] = []
    if not isinstance(item, dict):
        return ["evidence item is not an object"]
    required = ("evidence_id", "event_id", "claim_type", "observation_status", "time", "location", "impact", "provenance", "confidence", "independence_group", "limitations")
    errors.extend(f"{item.get('evidence_id', '<unknown>')}: missing {key}" for key in required if key not in item)
    if item.get("event_id") not in events:
        errors.append(f"{item.get('evidence_id')}: unknown event_id")
    if item.get("claim_type") not in CLAIMS:
        errors.append(f"{item.get('evidence_id')}: invalid claim_type")
    if item.get("observation_status") not in ROLES:
        errors.append(f"{item.get('evidence_id')}: invalid observation_status")
    errors.extend(validate_time(item.get("time"), f"{item.get('evidence_id')}.time"))
    errors.extend(validate_location(item.get("location"), f"{item.get('evidence_id')}.location"))
    if not isinstance(item.get("impact"), dict) or not isinstance(item["impact"].get("category"), str):
        errors.append(f"{item.get('evidence_id')}: impact category is required")
    provenance = item.get("provenance")
    if not isinstance(provenance, dict) or not valid_url(provenance.get("source_url")):
        errors.append(f"{item.get('evidence_id')}: HTTPS source_url is required")
    if not isinstance(item.get("confidence"), str) or item["confidence"] not in {"high", "medium", "low"}:
        errors.append(f"{item.get('evidence_id')}: confidence is invalid")
    if not isinstance(item.get("independence_group"), str) or not item["independence_group"]:
        errors.append(f"{item.get('evidence_id')}: independence_group is required")
    if not isinstance(item.get("limitations"), list) or not item["limitations"]:
        errors.append(f"{item.get('evidence_id')}: limitations are required")
    measurement = item.get("impact", {}).get("measurement") if isinstance(item.get("impact"), dict) else None
    if measurement is not None and (not finite(measurement.get("value")) or not isinstance(measurement.get("units"), str) or not isinstance(measurement.get("datum"), str)):
        errors.append(f"{item.get('evidence_id')}: measurements require finite value, units and datum")
    return errors


def validate() -> list[str]:
    library = json.loads(LIBRARY.read_text(encoding="utf-8"))
    dossiers = json.loads(EVENT_DOSSIERS.read_text(encoding="utf-8"))
    candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    errors: list[str] = []
    events = library.get("events", [])
    event_ids = {event.get("event_id") for event in events}
    if event_ids != EVENT_IDS:
        errors.append(f"event set mismatch: {sorted(event_ids)}")
    for event in events:
        if not isinstance(event.get("name"), str) or not parse_time(event.get("start_at")) or not parse_time(event.get("end_at")):
            errors.append(f"{event.get('event_id')}: invalid event identity/window")
        if event.get("time_precision") not in PRECISIONS:
            errors.append(f"{event.get('event_id')}: invalid event time_precision")
        if not isinstance(event.get("evidence_ids"), list) or not event["evidence_ids"]:
            errors.append(f"{event.get('event_id')}: evidence_ids required")
        if not isinstance(event.get("limitations"), list) or not event["limitations"]:
            errors.append(f"{event.get('event_id')}: limitations required")
    evidence = library.get("evidence", [])
    evidence_ids = [item.get("evidence_id") for item in evidence]
    if len(evidence_ids) != len(set(evidence_ids)):
        errors.append("evidence ids are not unique")
    errors.extend(error for item in evidence for error in validate_evidence(item, event_ids))
    referenced = {ref for event in events for ref in event.get("evidence_ids", [])}
    if referenced != set(evidence_ids):
        errors.append("event evidence_ids do not exactly cover evidence records")
    dossier_ids = {item.get("event_id") for item in dossiers.get("dossiers", [])}
    if dossier_ids != EVENT_IDS:
        errors.append("event dossiers do not cover all events")
    if not candidates.get("candidates") or not candidates.get("explicit_gaps"):
        errors.append("candidate inventory and explicit gaps are required")
    source_ids = {source.get("source_id") for source in sources.get("sources", [])}
    if len(source_ids) != len(sources.get("sources", [])):
        errors.append("source ids are not unique")
    source_records = {record for source in sources.get("sources", []) for record in source.get("records", [])}
    if not source_records.issuperset(set(evidence_ids)):
        errors.append("source register does not cover every evidence record")
    serialized = LIBRARY.read_text(encoding="utf-8")
    if "1JXUGjvs1vNafsfr3q_ySWvsYyo02kjKg" in serialized or "1JXUGjvs1vNafsfr3q_ySWvsYyo02kjKg" in EVENT_DOSSIERS.read_text(encoding="utf-8"):
        errors.append("private Drive folder identifier leaked into public records")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"PASS: IMPACT-001 schema, provenance, coordinates, joins and {len(json.loads(LIBRARY.read_text())['evidence'])} evidence records validated")
