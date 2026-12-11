#!/usr/bin/env python3
"""Bounded, source-preserving ingestion contracts for UNE monitoring files.

This module does not claim that UNE files are available or licensed for
redistribution.  It provides the reusable parser and profiler that can be run
against an authorized local copy or a supported future endpoint.  Raw values,
quality flags, timestamps, native units and rejection reasons remain distinct.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
from statistics import median

UTC = dt.timezone.utc
MAX_FILE_BYTES = 4 * 1024 * 1024
QUALITY_FLAGS = {"1", "2", "3", "4", "9"}
TIMESTAMP_FIELDS = ("timestamp", "time", "datetime", "date_time", "Date Time", "date")


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_timestamp(value: str) -> tuple[str, str] | None:
    """Parse an offset-bearing UNE timestamp and return UTC plus original offset."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    offset = parsed.strftime("%z")
    offset = offset[:3] + ":" + offset[3:] if len(offset) == 5 else offset
    return iso(parsed), offset


def numeric(value: str):
    if value is None or not str(value).strip():
        return None
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        return str(value)
    return int(number) if number.is_integer() else number


def quality(value: str | None) -> dict:
    raw = None if value is None or not str(value).strip() else str(value).strip()
    return {
        "raw": raw,
        "known": raw in QUALITY_FLAGS if raw is not None else False,
        "qualified": raw == "1",
        "meaning": {"1": "good", "2": "not_checked", "3": "suspect", "4": "bad", "9": "missing"}.get(raw, "missing_flag"),
    }


def _timestamp_field(headers: list[str]) -> str | None:
    return next((candidate for candidate in TIMESTAMP_FIELDS if candidate in headers), None)


def _variable_fields(headers: list[str], timestamp_field: str) -> list[str]:
    return [field for field in headers if field and field != timestamp_field and not field.endswith("_qc")]


def parse_csv_bytes(raw: bytes, *, station_id: str, source_url: str, file_name: str = "local.csv", max_bytes: int = MAX_FILE_BYTES) -> dict:
    """Normalize one UNE CSV while retaining raw values and rejection evidence."""
    result = {
        "schema_version": 1,
        "station_id": station_id,
        "source_url": source_url,
        "file_name": file_name,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "raw_bytes": len(raw),
        "status": "unavailable",
        "headers": [],
        "records": [],
        "rejected_rows": [],
        "duplicate_count": 0,
        "profile": {},
        "limitations": ["Native units and documented station metadata must be supplied separately; no unit conversion is inferred."],
    }
    if len(raw) > max_bytes:
        result["rejected_rows"].append({"reason": "file_exceeds_byte_budget", "raw_bytes": len(raw), "max_bytes": max_bytes})
        result["reason"] = "file exceeds bounded byte budget"
        return result
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text, newline=""))
        headers = list(reader.fieldnames or [])
    except (UnicodeDecodeError, csv.Error) as exc:
        result["reason"] = "malformed CSV: " + str(exc)
        return result
    result["headers"] = headers
    timestamp_field = _timestamp_field(headers)
    if not timestamp_field:
        result["reason"] = "no supported offset-bearing timestamp column"
        return result
    variables = _variable_fields(headers, timestamp_field)
    seen: dict[str, str] = {}
    qc_counts: dict[str, int] = {}
    intervals: list[float] = []
    previous: dt.datetime | None = None
    rows_seen = 0
    for row_number, row in enumerate(reader, start=2):
        rows_seen += 1
        stamp = parse_timestamp(row.get(timestamp_field, ""))
        if not stamp:
            result["rejected_rows"].append({"row": row_number, "reason": "malformed_or_timezone_missing_timestamp", "raw": dict(row)})
            continue
        observed_at, original_offset = stamp
        if None in row:
            result["rejected_rows"].append({"row": row_number, "reason": "extra_csv_columns", "raw": dict(row)})
            continue
        fingerprint = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        if observed_at in seen:
            result["duplicate_count"] += 1
            reason = "duplicate_exact_row" if seen[observed_at] == fingerprint else "duplicate_timestamp_conflict"
            result["rejected_rows"].append({"row": row_number, "reason": reason, "observed_at": observed_at})
            continue
        seen[observed_at] = fingerprint
        current = dt.datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
        if previous is not None:
            intervals.append((current - previous).total_seconds())
        previous = current
        values = {}
        for field in variables:
            flag = quality(row.get(field + "_qc"))
            qc_counts[flag["meaning"]] = qc_counts.get(flag["meaning"], 0) + 1
            values[field] = {
                "raw": row.get(field),
                "normalized": numeric(row.get(field)),
                "quality": flag,
                "qualified": flag["qualified"] and isinstance(numeric(row.get(field)), (int, float)) and not isinstance(numeric(row.get(field)), bool),
            }
        result["records"].append({
            "row": row_number,
            "observed_at": observed_at,
            "original_timestamp": row.get(timestamp_field),
            "original_offset": original_offset,
            "values": values,
        })
    times = [record["observed_at"] for record in result["records"]]
    result["status"] = "available" if result["records"] else "missing"
    result["profile"] = {
        "rows_seen": rows_seen,
        "records": len(result["records"]),
        "rejected_rows": len(result["rejected_rows"]),
        "variables": variables,
        "quality_counts": qc_counts,
        "start_at": min(times) if times else None,
        "end_at": max(times) if times else None,
        "interval_seconds_median": median(intervals) if intervals else None,
        "unqualified_values_are_retained": True,
    }
    return result


def parse_csv_file(path: Path, *, station_id: str, source_url: str, max_bytes: int = MAX_FILE_BYTES) -> dict:
    try:
        return parse_csv_bytes(path.read_bytes(), station_id=station_id, source_url=source_url, file_name=path.name, max_bytes=max_bytes)
    except OSError as exc:
        return {"schema_version": 1, "station_id": station_id, "source_url": source_url, "file_name": path.name, "status": "unavailable", "reason": type(exc).__name__ + ": " + str(exc), "records": [], "rejected_rows": []}


def unavailable_source(source_id: str, source_url: str, reason: str, *, retrieval_status: str = "blocked") -> dict:
    return {
        "schema_version": 1,
        "source_id": source_id,
        "source_url": source_url,
        "status": "unavailable",
        "retrieval_status": retrieval_status,
        "reason": reason,
        "records": [],
        "raw_sha256": None,
        "license_status": "not_verified",
    }

