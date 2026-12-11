#!/usr/bin/env python3
"""Validate a bounded USGS Cornish snapshot for display-only river context.

The adapter consumes a pre-collected snapshot so it cannot add visitor-driven
requests or alter the independent publication architecture.  It validates the
USGS OGC v1 identity, native units, station geography, timestamps, pagination
links and duplicate pages.  It never converts stage to MLLW or predicts an
estuary, Camp Ellis, flooding depth or beach impact.
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path
from urllib.parse import urlencode, urlsplit

UTC = dt.timezone.utc
USGS_HOST = "api.waterdata.usgs.gov"
USGS_PATH_PREFIX = "/ogcapi/v1/"
STATION_ID = "USGS-01066000"
STATION_NAME = "Saco River at Cornish, Maine"
DISCHARGE = "00060"
STAGE = "00065"


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def finite_number(value: object) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) and result >= 0 else None


def safe_next(url: object) -> str | None:
    """Allow only canonical HTTPS USGS OGC pagination links."""
    if not isinstance(url, str):
        return None
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname != USGS_HOST or not parsed.path.startswith(USGS_PATH_PREFIX):
        return None
    return url


def bounded_url(start: dt.datetime, end: dt.datetime, limit: int = 200) -> str:
    if end <= start:
        raise ValueError("end must be after start")
    query = urlencode({
        "f": "json",
        "limit": min(max(int(limit), 1), 200),
        "monitoring_location_id": STATION_ID,
        "datetime": f"{iso(start)}/{iso(end)}",
    })
    return f"https://{USGS_HOST}{USGS_PATH_PREFIX}collections/continuous/items?{query}"


def _unit_ok(parameter: str, unit: object) -> bool:
    normalized = str(unit or "").lower().replace("³", "3").replace("^", "")
    if parameter == DISCHARGE:
        return normalized in {"ft3/s", "ft3/sec", "cfs", "ft3 per s"}
    return normalized == "ft"


def _qualifiers(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if isinstance(item, (str, int, float))]
    if isinstance(value, str) and value:
        return [value]
    return []


def parse_feature_collection(payload: object, start: dt.datetime, end: dt.datetime, now: dt.datetime) -> tuple[list[dict], list[str]]:
    """Parse one page; return normalized records and reasons for rejected rows."""
    if not isinstance(payload, dict) or payload.get("type") != "FeatureCollection" or not isinstance(payload.get("features"), list):
        return [], ["page is not a GeoJSON FeatureCollection"]
    records: list[dict] = []
    rejected: list[str] = []
    for index, feature in enumerate(payload["features"]):
        props = feature.get("properties") if isinstance(feature, dict) else None
        if not isinstance(props, dict):
            rejected.append(f"feature {index}: properties missing")
            continue
        if props.get("monitoring_location_id") != STATION_ID:
            rejected.append(f"feature {index}: unexpected station")
            continue
        parameter = str(props.get("parameter_code") or "")
        if parameter not in {DISCHARGE, STAGE}:
            rejected.append(f"feature {index}: unsupported parameter")
            continue
        stamp = parse_time(props.get("time"))
        value = finite_number(props.get("value"))
        if not stamp or not (start <= stamp <= end):
            rejected.append(f"feature {index}: timestamp outside bounded query")
            continue
        if stamp > now + dt.timedelta(minutes=5):
            rejected.append(f"feature {index}: future observation")
            continue
        if value is None or not _unit_ok(parameter, props.get("unit_of_measure")):
            rejected.append(f"feature {index}: missing/non-finite value or unit")
            continue
        records.append({
            "parameter_code": parameter,
            "valid_at": iso(stamp),
            "value": round(value, 3),
            "unit": "ft^3/s" if parameter == DISCHARGE else "ft",
            "vertical_datum": "station_gage_datum" if parameter == STAGE else None,
            "approval_status": str(props.get("approval_status") or "unknown"),
            "qualifiers": _qualifiers(props.get("qualifier")),
            "source_id": str(feature.get("id") or ""),
        })
    return records, rejected


def parse_pages(pages: list[dict], start: dt.datetime, end: dt.datetime, now: dt.datetime, max_pages: int = 8, max_bytes: int = 2_000_000) -> dict:
    """Parse bounded pages and deduplicate exact repeats without hiding conflicts."""
    if not isinstance(pages, list) or not pages:
        return {"status": "unavailable", "reason": "no source pages", "records": [], "rejected": []}
    if len(pages) > max_pages:
        return {"status": "unavailable", "reason": "page budget exceeded", "records": [], "rejected": []}
    total_bytes = sum(len(json.dumps(item, separators=(",", ":"))) for item in pages)
    if total_bytes > max_bytes:
        return {"status": "unavailable", "reason": "byte budget exceeded", "records": [], "rejected": []}
    records: dict[tuple[str, str], dict] = {}
    rejected: list[str] = []
    duplicate_count = 0
    page_links: list[str] = []
    for page_index, page in enumerate(pages):
        payload = page.get("payload") if isinstance(page, dict) and "payload" in page else page
        rows, errors = parse_feature_collection(payload, start, end, now)
        rejected.extend([f"page {page_index}: {error}" for error in errors])
        for row in rows:
            key = row["parameter_code"], row["valid_at"]
            previous = records.get(key)
            if previous is None:
                records[key] = row
            else:
                comparable = ("parameter_code", "valid_at", "value", "unit", "vertical_datum", "approval_status", "qualifiers")
                if any(previous[field] != row[field] for field in comparable):
                    return {"status": "unavailable", "reason": "conflicting duplicate observation", "records": [], "rejected": rejected}
                duplicate_count += 1
        if isinstance(page, dict):
            next_link = ((payload or {}).get("links") or []) if isinstance(payload, dict) else []
            for link in next_link:
                if isinstance(link, dict) and link.get("rel") == "next":
                    safe = safe_next(link.get("href"))
                    if not safe:
                        return {"status": "unavailable", "reason": "untrusted pagination link", "records": [], "rejected": rejected}
                    page_links.append(safe)
    ordered = sorted(records.values(), key=lambda row: (row["valid_at"], row["parameter_code"]))
    return {
        "status": "available" if ordered else "unavailable",
        "reason": None if ordered else "no valid observations",
        "records": ordered,
        "rejected": rejected,
        "page_count": len(pages),
        "duplicate_count": duplicate_count,
        "next_links": page_links,
    }


def validate_nwps_forecast(payload: object) -> dict:
    """Reject the known not-current/sentinel NWPS forecast response."""
    if not isinstance(payload, dict):
        return {"status": "unavailable", "reason": "NWPS forecast response missing"}
    if payload.get("usgsId") not in {"01066000", STATION_ID} or payload.get("name") not in {"Saco River at Cornish", STATION_NAME}:
        return {"status": "unavailable", "reason": "NWPS station identity is not Cornish"}
    forecast = (payload.get("status") or {}).get("forecast") or {}
    primary = forecast.get("primary")
    valid_time = parse_time(forecast.get("validTime"))
    if primary in (-999, "-999", -999.0) or forecast.get("floodCategory") == "fcst_not_current" or not valid_time:
        return {"status": "unavailable", "reason": "NWPS forecast is not current or carries a sentinel value"}
    return {
        "status": "available",
        "valid_at": iso(valid_time),
        "stage_ft_station_gage_datum": finite_number(primary),
        "flow_cfs": finite_number(forecast.get("secondary")),
        "limitation": "NWPS forecast is station-native and not an estuary or Camp Ellis forecast.",
    }


def unavailable(reason: str, retrieved_at: object = None) -> dict:
    return {
        "schema_version": 1,
        "status": "unavailable",
        "station": {"id": STATION_ID, "name": STATION_NAME},
        "retrieved_at": retrieved_at if isinstance(retrieved_at, str) else None,
        "observations": [],
        "forecast": {"status": "unavailable", "reason": "NWPS forecast not collected"},
        "limitation": "Upstream Cornish context is not an estuary, Camp Ellis, MLLW, flood-depth, or beach-impact forecast.",
        "reason": reason,
    }


def build(snapshot_path: Path, at: dt.datetime, max_age_minutes: int = 60) -> dict:
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return unavailable("source snapshot missing")
    except (OSError, json.JSONDecodeError):
        return unavailable("source snapshot malformed")
    if not isinstance(snapshot, dict):
        return unavailable("source snapshot is not an object")
    metadata = snapshot.get("metadata") or {}
    if metadata.get("id") not in {STATION_ID, "01066000"} or metadata.get("name") != STATION_NAME:
        return unavailable("station identity is not the verified Cornish gauge")
    start = parse_time((snapshot.get("request") or {}).get("start"))
    end = parse_time((snapshot.get("request") or {}).get("end"))
    retrieved = parse_time(snapshot.get("retrieved_at"))
    if not start or not end or end <= start:
        return unavailable("bounded UTC request interval missing", snapshot.get("retrieved_at"))
    if not retrieved:
        return unavailable("source retrieval timestamp missing")
    parsed = parse_pages(snapshot.get("pages") or [], start, end, at)
    age_minutes = max(0, int((at - retrieved).total_seconds() // 60))
    stale = age_minutes > max_age_minutes or retrieved > at + dt.timedelta(minutes=5)
    forecast = validate_nwps_forecast(snapshot.get("nwps_forecast")) if "nwps_forecast" in snapshot else {"status": "unavailable", "reason": "NWPS forecast not collected"}
    if parsed["status"] != "available":
        return unavailable(parsed["reason"] or "no valid observations", iso(retrieved)) | {"rejected": parsed.get("rejected", []), "forecast": forecast}
    if stale:
        return unavailable("source snapshot is stale", iso(retrieved)) | {"observations": parsed["records"], "rejected": parsed.get("rejected", []), "forecast": forecast}
    return {
        "schema_version": 1,
        "status": "available",
        "station": {
            "id": STATION_ID,
            "name": STATION_NAME,
            "latitude": metadata.get("latitude"),
            "longitude": metadata.get("longitude"),
            "site_altitude_ft_navd88": metadata.get("altitude_ft_navd88"),
        },
        "retrieved_at": iso(retrieved),
        "request": {"start": iso(start), "end": iso(end)},
        "observations": parsed["records"],
        "forecast": forecast,
        "page_count": parsed.get("page_count", 0),
        "rejected_count": len(parsed.get("rejected", [])),
        "freshness": {"age_minutes": age_minutes, "threshold_minutes": max_age_minutes},
        "source": "USGS OGC API v1 continuous observations",
        "limitation": "Discharge is upstream context. Stage uses station gage datum, not MLLW. No estuary, Camp Ellis, flood-depth, runup, or beach-impact inference is made.",
    }
