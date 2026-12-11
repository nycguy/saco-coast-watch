#!/usr/bin/env python3
"""Validate forecast-run archives and report capture health only.

This module deliberately stops before forecast verification or accuracy
statistics.  A run is an issued native series with explicit identity,
station/datum evidence, timestamps, capture kind and raw hash.  Retrospective
archives can be retained for research but are never operationally eligible.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path

UTC = dt.timezone.utc
ROLES = {"realtime", "retrospective_archive"}
SHA256 = 64


def parse_time(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def finite(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def canonical_bytes(run):
    return len(json.dumps(run, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def validate_run(run, now=None):
    now = now or dt.datetime.now(UTC)
    if not isinstance(run, dict):
        return {"status": "invalid", "reason": "run is not an object"}
    required = ("schema_version", "run_id", "product_id", "geographic_id", "nominal_cycle_at", "issued_at", "first_captured_at", "publication_at", "capture_kind", "unit", "vertical_datum", "model_station_coordinates", "geographic_match_evidence", "points", "source_url", "raw_sha256", "variable")
    missing = [key for key in required if key not in run]
    if missing:
        return {"status": "invalid", "reason": "missing fields: " + ", ".join(missing)}
    if run.get("schema_version") != 1 or not all(isinstance(run.get(key), str) and run[key].strip() for key in ("run_id", "product_id", "geographic_id", "unit", "vertical_datum", "geographic_match_evidence", "source_url", "variable")):
        return {"status": "invalid", "reason": "identity/unit/datum/source fields are invalid"}
    if run.get("capture_kind") not in ROLES:
        return {"status": "invalid", "reason": "capture kind is invalid"}
    if not str(run.get("source_url")).startswith("https://"):
        return {"status": "invalid", "reason": "source URL is not HTTPS"}
    raw_hash = run.get("raw_sha256")
    if not isinstance(raw_hash, str) or len(raw_hash) != SHA256 or any(ch not in "0123456789abcdefABCDEF" for ch in raw_hash):
        return {"status": "invalid", "reason": "raw_sha256 is not a SHA-256 value"}
    if run.get("model_station_coordinates") is not None:
        coords = run.get("model_station_coordinates")
        if not isinstance(coords, list) or len(coords) != 2 or any(finite(value) is None for value in coords):
            return {"status": "invalid", "reason": "model station coordinates are invalid"}
    times = {key: parse_time(run.get(key)) for key in ("nominal_cycle_at", "issued_at", "first_captured_at", "publication_at")}
    if not times["issued_at"]:
        return {"status": "invalid", "reason": "genuine issuance timestamp is required"}
    if not times["first_captured_at"]:
        return {"status": "invalid", "reason": "first capture timestamp is required"}
    if times["issued_at"] > now + dt.timedelta(minutes=5):
        return {"status": "invalid", "reason": "issuance is in the future"}
    if times["first_captured_at"] > now + dt.timedelta(minutes=5):
        return {"status": "invalid", "reason": "first capture is in the future"}
    if times["publication_at"] and times["publication_at"] < times["first_captured_at"]:
        return {"status": "invalid", "reason": "publication precedes first capture"}
    points = run.get("points")
    if not isinstance(points, list) or not points:
        return {"status": "invalid", "reason": "forecast points are missing"}
    seen = set(); valid_points = 0; first_valid = None; last_valid = None; preissuance_points = 0
    for point in points:
        if not isinstance(point, dict) or not isinstance(point.get("quality_flags"), list):
            return {"status": "invalid", "reason": "point quality flags are invalid"}
        valid_at = parse_time(point.get("valid_at")); value = finite(point.get("value"))
        if not valid_at or value is None:
            return {"status": "invalid", "reason": "point timestamp/value is invalid"}
        if valid_at in seen:
            return {"status": "invalid", "reason": "duplicate valid timestamp in run"}
        seen.add(valid_at); valid_points += 1
        if valid_at < times["issued_at"]:
            preissuance_points += 1
        first_valid = valid_at if first_valid is None or valid_at < first_valid else first_valid
        last_valid = valid_at if last_valid is None or valid_at > last_valid else last_valid
    if last_valid < times["issued_at"]:
        return {"status": "invalid", "reason": "all forecast points precede issuance"}
    late = times["first_captured_at"] > first_valid
    retrospective = run.get("capture_kind") == "retrospective_archive"
    operational_eligible = not late and not retrospective and preissuance_points == 0
    reasons = []
    if late: reasons.append("first capture is after first valid forecast point")
    if preissuance_points: reasons.append("source response contains points before issuance; retained but not eligible")
    if retrospective: reasons.append("retrospective archive is not an operational cohort")
    return {
        "status": "valid",
        "run_id": run["run_id"],
        "product_id": run["product_id"],
        "issued_at": times["issued_at"].isoformat().replace("+00:00", "Z"),
        "first_valid_at": first_valid.isoformat().replace("+00:00", "Z"),
        "last_valid_at": last_valid.isoformat().replace("+00:00", "Z"),
        "point_count": valid_points,
        "preissuance_point_count": preissuance_points,
        "bytes": canonical_bytes(run),
        "capture_kind": run["capture_kind"],
        "late": late,
        "operational_eligible": operational_eligible,
        "eligibility_reasons": reasons,
    }


def archive_health(runs, now=None, max_bytes=25 * 1024 * 1024, max_age_days=90):
    now = now or dt.datetime.now(UTC)
    if not isinstance(runs, list):
        return {"schema_version": 1, "status": "unavailable", "reason": "archive is not a list", "runs": []}
    results = []; seen = set(); duplicate_count = 0; total_bytes = 0
    for run in runs:
        identity = (run.get("product_id"), run.get("run_id"), run.get("issued_at")) if isinstance(run, dict) else None
        if identity in seen:
            duplicate_count += 1
            continue
        if identity: seen.add(identity)
        result = validate_run(run, now)
        issued = parse_time(run.get("issued_at")) if isinstance(run, dict) else None
        if result.get("status") == "valid" and issued and issued < now - dt.timedelta(days=max_age_days):
            result["retention_status"] = "outside_rolling_window"
        elif result.get("status") == "valid":
            result["retention_status"] = "within_rolling_window"
        total_bytes += result.get("bytes", 0)
        results.append(result)
    over_budget = total_bytes > max_bytes
    if over_budget:
        for result in results:
            result["archive_status"] = "over_byte_budget"
    valid = [item for item in results if item.get("status") == "valid"]
    return {
        "schema_version": 1,
        "status": "available" if results else "unavailable",
        "archive_mode": "health_only_no_accuracy_claim",
        "run_count": len(results),
        "valid_run_count": len(valid),
        "operational_eligible_run_count": sum(1 for item in valid if item.get("operational_eligible")),
        "retrospective_run_count": sum(1 for item in valid if item.get("capture_kind") == "retrospective_archive"),
        "late_run_count": sum(1 for item in valid if item.get("late")),
        "duplicate_count": duplicate_count,
        "bytes": total_bytes,
        "max_bytes": max_bytes,
        "over_byte_budget": over_budget,
        "retention_window_days": max_age_days,
        "runs": results,
        "limitations": "Archive health describes capture completeness only. No forecast accuracy, skill, beach impact or observation equivalence is inferred.",
    }


def load(path: Path, now=None, max_bytes=25 * 1024 * 1024):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return archive_health([], now=now, max_bytes=max_bytes) | {"status": "unavailable", "reason": "archive source missing"}
    except (OSError, json.JSONDecodeError):
        return archive_health([], now=now, max_bytes=max_bytes) | {"status": "unavailable", "reason": "archive source malformed"}
    runs = payload.get("runs") if isinstance(payload, dict) else payload
    return archive_health(runs, now=now, max_bytes=max_bytes)
