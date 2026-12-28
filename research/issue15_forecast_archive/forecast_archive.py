"""Deterministic, non-production forecast archive and verification primitives.

This package deliberately has no network, scheduler, filesystem, or production
application dependency. A future collector may pass an exact response body and
source metadata to these functions after it has applied the FCST-001/002
collection and approval gates.
"""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable


LEAD_HOURS = (24, 12, 6, 3)
MIN_OBSERVATION_SAMPLES = 2
ALLOWED_FORECAST_SOURCE_ROLES = {"operational_forecast"}
REQUIRED_FORECAST_FIELDS = (
    "source",
    "source_role",
    "product_id",
    "station_id",
    "variable",
    "unit",
    "datum",
    "issued_at",
    "fetched_at",
    "values",
    "raw_payload",
    "raw_payload_sha256",
)


def parse_utc(value: str) -> datetime:
    """Parse an ISO timestamp and return an aware UTC datetime."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty ISO-8601 string")
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"invalid ISO-8601 timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a UTC offset")
    return parsed.astimezone(timezone.utc)


def iso_utc(value: str | datetime) -> str:
    if isinstance(value, str):
        parsed = parse_utc(value)
    else:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must include a UTC offset")
        parsed = value.astimezone(timezone.utc)
    return parsed.isoformat().replace("+00:00", "Z")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha256_bytes(raw_payload: bytes) -> str:
    return hashlib.sha256(raw_payload).hexdigest()


def _identity(run: dict[str, Any]) -> str:
    raw = "|".join(
        str(run[field])
        for field in ("source", "product_id", "station_id", "variable", "unit", "datum", "issued_at", "raw_payload_sha256")
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def validate_forecast_run(run: dict[str, Any]) -> dict[str, Any]:
    """Validate and canonicalize one as-issued forecast run.

    A forecast run is immutable once accepted. Every valid time must be at or
    after issue time; pre-issue values are rejected instead of being silently
    trimmed. Raw bytes are represented by their externally computed SHA-256.
    """

    missing = [field for field in REQUIRED_FORECAST_FIELDS if field not in run]
    if missing:
        raise ValueError(f"forecast run missing fields: {', '.join(missing)}")
    if run["source_role"] not in ALLOWED_FORECAST_SOURCE_ROLES:
        raise ValueError("source_role must be operational_forecast")
    if not isinstance(run["values"], list) or not run["values"]:
        raise ValueError("forecast run values must be a non-empty list")
    issued = parse_utc(run["issued_at"])
    fetched = parse_utc(run["fetched_at"])
    if fetched < issued:
        raise ValueError("fetched_at cannot precede issued_at")
    raw_payload = run["raw_payload"]
    if isinstance(raw_payload, str):
        raw_bytes = raw_payload.encode("utf-8")
    elif isinstance(raw_payload, bytes):
        raw_bytes = raw_payload
    else:
        raise ValueError("raw_payload must be UTF-8 text or bytes")
    raw_hash = str(run["raw_payload_sha256"])
    if len(raw_hash) != 64 or any(char not in "0123456789abcdef" for char in raw_hash.lower()):
        raise ValueError("raw_payload_sha256 must be a hexadecimal SHA-256")
    if sha256_bytes(raw_bytes) != raw_hash.lower():
        raise ValueError("raw_payload_sha256 does not match raw_payload")
    normalized_values: list[dict[str, Any]] = []
    seen_times: set[str] = set()
    for point in run["values"]:
        if not isinstance(point, dict) or "valid_at" not in point or "value" not in point:
            raise ValueError("each forecast value needs valid_at and value")
        valid_at = parse_utc(point["valid_at"])
        if valid_at < issued:
            raise ValueError("forecast contains a valid time before issuance")
        valid_key = iso_utc(valid_at)
        if valid_key in seen_times:
            raise ValueError(f"duplicate forecast valid time: {valid_key}")
        seen_times.add(valid_key)
        numeric = point["value"]
        if isinstance(numeric, bool) or not isinstance(numeric, (int, float)) or not math.isfinite(float(numeric)):
            raise ValueError("forecast values must be finite numbers")
        normalized_values.append({"valid_at": valid_key, "value": float(numeric)})
    normalized = dict(run)
    for field in ("issued_at", "fetched_at"):
        normalized[field] = iso_utc(run[field])
    normalized["values"] = sorted(normalized_values, key=lambda point: point["valid_at"])
    normalized["raw_payload_sha256"] = raw_hash.lower()
    normalized["archive_key"] = _identity(normalized)
    return normalized


def validate_observation(observation: dict[str, Any]) -> dict[str, Any]:
    required = ("station_id", "variable", "unit", "datum", "observed_at", "value", "quality")
    missing = [field for field in required if field not in observation]
    if missing:
        raise ValueError(f"observation missing fields: {', '.join(missing)}")
    observed_at = iso_utc(observation["observed_at"])
    value = observation["value"]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValueError("observation value must be finite")
    normalized = dict(observation)
    normalized["observed_at"] = observed_at
    normalized["value"] = float(value)
    normalized["quality"] = str(observation["quality"])
    if not normalized["quality"]:
        raise ValueError("observation quality is required")
    normalized["observation_key"] = hashlib.sha256(
        canonical_json({key: normalized[key] for key in required})
    ).hexdigest()
    return normalized


def new_archive() -> dict[str, Any]:
    return {"schema_version": 1, "forecasts": [], "observations": [], "events": []}


def append_forecast(archive: dict[str, Any], run: dict[str, Any]) -> str:
    normalized = validate_forecast_run(run)
    same_product = [
        item for item in archive["forecasts"]
        if item["source"] == normalized["source"]
        and item["product_id"] == normalized["product_id"]
        and item["issued_at"] == normalized["issued_at"]
    ]
    if any(item["raw_payload_sha256"] == normalized["raw_payload_sha256"] for item in same_product):
        return "duplicate"
    if same_product:
        normalized["revision"] = max(int(item.get("revision", 0)) for item in same_product) + 1
        normalized["revision_of"] = same_product[-1]["archive_key"]
    else:
        normalized["revision"] = 0
    archive["forecasts"].append(normalized)
    return normalized["archive_key"]


def append_observation(archive: dict[str, Any], observation: dict[str, Any]) -> str:
    normalized = validate_observation(observation)
    if any(item["observation_key"] == normalized["observation_key"] for item in archive["observations"]):
        return "duplicate"
    archive["observations"].append(normalized)
    return normalized["observation_key"]


def _compatible(run: dict[str, Any], *, station_id: str, variable: str, unit: str, datum: str) -> bool:
    if not isinstance(run, dict):
        return False
    return all(run.get(field) == expected for field, expected in {
        "station_id": station_id, "variable": variable, "unit": unit, "datum": datum
    }.items())


def _points_in_window(run: dict[str, Any], start: datetime, end: datetime) -> list[dict[str, Any]]:
    values = run.get("values")
    if not isinstance(values, list):
        return []
    points = []
    for point in values:
        if not isinstance(point, dict) or "valid_at" not in point or "value" not in point:
            continue
        value = point["value"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            continue
        try:
            valid_at = parse_utc(point["valid_at"])
        except (TypeError, ValueError):
            continue
        if start <= valid_at <= end:
            points.append({"valid_at": iso_utc(valid_at), "value": float(value)})
    return points


def _peak(points: Iterable[dict[str, Any]]) -> tuple[float, datetime] | None:
    points = list(points)
    if not points:
        return None
    point = max(points, key=lambda item: (float(item["value"]), item["valid_at"]))
    return float(point["value"]), parse_utc(point["valid_at"])


def observed_peak(observations: Iterable[dict[str, Any]], *, start: str, end: str, quality: set[str] | None = None) -> dict[str, Any] | None:
    start_at, end_at = parse_utc(start), parse_utc(end)
    allowed = quality or {"approved", "verified"}
    points = []
    for item in observations if isinstance(observations, (list, tuple)) else []:
        item_quality = item.get("quality") if isinstance(item, dict) else None
        if not isinstance(item, dict) or not isinstance(item_quality, str) or item_quality not in allowed:
            continue
        if "observed_at" not in item or "value" not in item:
            continue
        value = item["value"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            continue
        try:
            observed_at = parse_utc(item["observed_at"])
        except (TypeError, ValueError):
            continue
        if start_at <= observed_at <= end_at:
            points.append({"value": float(value), "valid_at": iso_utc(observed_at), "observed_at": iso_utc(observed_at)})
    peak = _peak([{"value": item["value"], "valid_at": item["observed_at"]} for item in points])
    if peak is None:
        return None
    return {"value": peak[0], "observed_at": iso_utc(peak[1]), "sample_count": len(points)}


def select_latest_available(
    forecasts: Iterable[dict[str, Any]],
    *,
    cutoff: str,
    station_id: str,
    variable: str,
    unit: str,
    datum: str,
    window_start: str,
    window_end: str,
) -> dict[str, Any] | None:
    cutoff_at = parse_utc(cutoff)
    start_at, end_at = parse_utc(window_start), parse_utc(window_end)
    candidates = []
    for run in forecasts if isinstance(forecasts, (list, tuple)) else []:
        try:
            if not isinstance(run, dict) or run.get("source_role") not in ALLOWED_FORECAST_SOURCE_ROLES:
                continue
            issued_at = parse_utc(run["issued_at"])
            fetched_at = parse_utc(run["fetched_at"])
            if fetched_at < issued_at or issued_at > cutoff_at or not _compatible(run, station_id=station_id, variable=variable, unit=unit, datum=datum):
                continue
            values = run.get("values")
            if not isinstance(values, list) or any(
                not isinstance(point, dict) or "valid_at" not in point or parse_utc(point["valid_at"]) < issued_at
                for point in values
            ):
                continue
            points = _points_in_window(run, start_at, end_at)
            if points and run.get("archive_key"):
                revision = int(run.get("revision", 0))
                if revision < 0:
                    continue
                candidates.append((issued_at, fetched_at, revision, run, points))
        except (KeyError, TypeError, ValueError):
            continue
    if not candidates:
        return None
    _, _, _, run, points = max(candidates, key=lambda item: (item[0], item[1], item[2], item[3]["archive_key"]))
    peak = _peak(points)
    assert peak is not None
    return {
        "archive_key": run["archive_key"],
        "issued_at": run["issued_at"],
        "forecast_value": peak[0],
        "forecast_at": iso_utc(peak[1]),
        "revision": run.get("revision", 0),
    }


def verify_event(
    archive: dict[str, Any],
    *,
    event_id: str,
    station_id: str,
    variable: str,
    unit: str,
    datum: str,
    event_start: str,
    event_end: str,
    peak_at: str | None = None,
    lead_hours: tuple[int, ...] = LEAD_HOURS,
) -> dict[str, Any]:
    if not isinstance(archive, dict):
        return {"event_id": event_id, "status": "missing_observation", "lead_results": []}
    observations = archive.get("observations")
    forecasts = archive.get("forecasts")
    if not isinstance(observations, list):
        return {"event_id": event_id, "status": "missing_observation", "lead_results": []}
    actual = observed_peak(
        [item for item in observations if _compatible(item, station_id=station_id, variable=variable, unit=unit, datum=datum)],
        start=event_start,
        end=event_end,
    )
    result: dict[str, Any] = {"event_id": event_id, "status": "missing_observation", "lead_results": []}
    if actual is None:
        return result
    event_start_at, event_end_at = parse_utc(event_start), parse_utc(event_end)
    actual_at = parse_utc(actual["observed_at"])
    if peak_at:
        supplied_peak_at = parse_utc(peak_at)
        if not event_start_at <= supplied_peak_at <= event_end_at:
            raise ValueError("peak_at must fall within the event window")
        if supplied_peak_at != actual_at:
            raise ValueError("peak_at does not match the deterministic observed peak")
    if not event_start_at <= actual_at <= event_end_at:
        raise ValueError("peak_at must fall within the event window")
    if actual["sample_count"] < MIN_OBSERVATION_SAMPLES:
        return {
            "event_id": event_id,
            "status": "insufficient_sample",
            "actual_peak": actual,
            "lead_results": [],
        }
    result.update({"status": "ok", "actual_peak": actual, "lead_results": []})
    for lead in lead_hours:
        cutoff = actual_at - timedelta(hours=lead)
        selected = select_latest_available(
            forecasts if isinstance(forecasts, list) else [], cutoff=iso_utc(cutoff), station_id=station_id,
            variable=variable, unit=unit, datum=datum, window_start=event_start, window_end=event_end,
        )
        if selected is None:
            result["lead_results"].append({"lead_hours": lead, "status": "missing_forecast", "cutoff_at": iso_utc(cutoff)})
            continue
        forecast_at = parse_utc(selected["forecast_at"])
        result["lead_results"].append({
            "lead_hours": lead,
            "status": "eligible",
            "cutoff_at": iso_utc(cutoff),
            "forecast": selected,
            "signed_error": selected["forecast_value"] - actual["value"],
            "absolute_error": abs(selected["forecast_value"] - actual["value"]),
            "timing_error_seconds": (forecast_at - actual_at).total_seconds(),
        })
    return result


def metrics(verification_results: Iterable[dict[str, Any]]) -> dict[str, Any]:
    by_lead: dict[str, list[dict[str, Any]]] = {}
    for result in verification_results:
        for row in result.get("lead_results", []):
            if row.get("status") == "eligible":
                by_lead.setdefault(str(row["lead_hours"]), []).append(row)
    output: dict[str, Any] = {"schema_version": 1, "leads": {}}
    for lead, rows in sorted(by_lead.items(), key=lambda item: int(item[0])):
        signed = [float(row["signed_error"]) for row in rows]
        absolute = [float(row["absolute_error"]) for row in rows]
        timing = [float(row["timing_error_seconds"]) for row in rows]
        output["leads"][lead] = {
            "sample_count": len(rows),
            "bias": sum(signed) / len(signed),
            "mae": sum(absolute) / len(absolute),
            "rmse": math.sqrt(sum(error * error for error in signed) / len(signed)),
            "mean_timing_error_seconds": sum(timing) / len(timing),
        }
    return output
