#!/usr/bin/env python3
"""Bounded acquisition, normalization and retrieval for issued forecast runs.

This module is deliberately source-agnostic at the storage boundary.  The NWS
grid parser is included because it exposes a genuine update time and native
valid intervals.  A successful capture is evidence of acquisition, not proof
of station equivalence or forecast skill.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

UTC = dt.timezone.utc
DEFAULT_MAX_BYTES = 2 * 1024 * 1024
DEFAULT_MAX_RUNS = 500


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


def parse_valid_interval(value: object) -> tuple[dt.datetime, dt.datetime] | None:
    """Return both bounds of an RFC3339/ISO8601 NWS valid interval."""
    if not isinstance(value, str) or "/" not in value:
        return None
    start = parse_time(value.split("/", 1)[0])
    duration = value.split("/", 1)[1]
    match = re.fullmatch(r"P(?:(?P<days>\d+(?:\.\d+)?)D)?(?:T(?:(?P<hours>\d+(?:\.\d+)?)H)?(?:(?P<minutes>\d+(?:\.\d+)?)M)?(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?", duration)
    if not start or not match:
        return None
    seconds = sum(float(match.group(name) or 0) * multiplier for name, multiplier in (("days", 86400), ("hours", 3600), ("minutes", 60), ("seconds", 1)))
    return (start, start + dt.timedelta(seconds=seconds)) if seconds > 0 else None


def finite(value: object) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and abs(number) != float("inf") else None


def fetch_bytes(url: str, timeout: float = 15, max_bytes: int = DEFAULT_MAX_BYTES, opener=urlopen) -> tuple[bytes, dt.datetime]:
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("source URL must be HTTPS")
    request = Request(url, headers={"User-Agent": "SacoCast-Campaign-II/1.0 (+https://nycguy.github.io/saco-coast-watch/)", "Accept": "application/geo+json, application/json"})
    with opener(request, timeout=timeout) as response:
        declared = response.headers.get("Content-Length")
        if declared and int(declared) > max_bytes:
            raise ValueError("source response exceeds byte budget")
        chunks, total = [], 0
        while True:
            chunk = response.read(min(64 * 1024, max_bytes - total + 1))
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError("source response exceeds byte budget")
            chunks.append(chunk)
    return b"".join(chunks), dt.datetime.now(UTC)


def _period_points(payload: dict, field: str) -> list[dict]:
    properties = payload.get("properties") if isinstance(payload, dict) else None
    series = properties.get(field) if isinstance(properties, dict) else None
    rows = series.get("values") if isinstance(series, dict) else series
    if not isinstance(rows, list):
        return []
    points, seen = [], set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        interval = parse_valid_interval(row.get("validTime"))
        value = finite(row.get("value"))
        if not interval or value is None or interval[0] in seen:
            continue
        valid_at, valid_end = interval
        seen.add(valid_at)
        points.append({"valid_at": iso(valid_at), "valid_end": iso(valid_end), "value": value, "quality_flags": [], "native_valid_time": row.get("validTime")})
    return points


def normalize_nws_grid(payload: dict, raw: bytes, source_url: str, retrieved_at: dt.datetime, *, field: str = "waveHeight", product_id: str = "nws-gyx-grid-70-49-wave-height", geography_id: str = "GYX/70,49", unit: str = "m", vertical_datum: str = "not_applicable") -> dict:
    if not isinstance(payload, dict) or not isinstance(payload.get("properties"), dict):
        raise ValueError("NWS grid payload is malformed")
    props = payload["properties"]
    issued = parse_time(props.get("updateTime"))
    points = _period_points(payload, field)
    if not issued or not points:
        raise ValueError("NWS grid has no genuine update time or usable points")
    native_series = props.get(field) if isinstance(props.get(field), dict) else {}
    native_unit = native_series.get("uom")
    unit = {"wmoUnit:m": "m", "nwsUnit:s": "s", "wmoUnit:degree_(angle)": "deg"}.get(native_unit, unit)
    run_id = f"{product_id}:{iso(issued)}"
    return {
        "schema_version": 1,
        "run_id": run_id,
        "product_id": product_id,
        "geographic_id": geography_id,
        "nominal_cycle_at": iso(issued),
        "issued_at": iso(issued),
        "first_captured_at": iso(retrieved_at),
        "publication_at": iso(retrieved_at),
        "capture_kind": "realtime",
        "unit": unit,
        "vertical_datum": vertical_datum,
        "model_station_coordinates": None,
        "geographic_match_evidence": "NWS API gridpoint identity GYX/70,49; native grid guidance, not an individual beach or gauge.",
        "points": points,
        "source_url": source_url,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "variable": field,
        "source_identity": "National Weather Service|" + source_url,
        "station_identity": geography_id,
        "provenance": {"provider": "National Weather Service", "retrieved_at": iso(retrieved_at), "parser": "forecast_archive.normalize_nws_grid"},
    }


def capture_nws_grid(url: str, **kwargs) -> dict:
    raw, retrieved_at = fetch_bytes(url, max_bytes=kwargs.pop("max_bytes", DEFAULT_MAX_BYTES), timeout=kwargs.pop("timeout", 15))
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("NWS grid response is not JSON") from exc
    return normalize_nws_grid(payload, raw, url, retrieved_at, **kwargs)


def dedupe_runs(runs: list[dict]) -> tuple[list[dict], int]:
    output, seen = [], set()
    duplicates = 0
    for run in runs:
        key = (run.get("product_id"), run.get("run_id"), run.get("issued_at"), run.get("raw_sha256")) if isinstance(run, dict) else None
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        output.append(run)
    return output, duplicates


def bounded_runs(runs: list[dict], now: dt.datetime | None = None, *, max_runs: int = DEFAULT_MAX_RUNS, retention_days: int = 90, max_bytes: int = 25 * 1024 * 1024) -> dict:
    now = now or dt.datetime.now(UTC)
    retained = []
    for run in runs if isinstance(runs, list) else []:
        issued = parse_time(run.get("issued_at")) if isinstance(run, dict) else None
        if issued and issued >= now - dt.timedelta(days=retention_days):
            retained.append(run)
    retained.sort(key=lambda item: parse_time(item.get("issued_at")) or dt.datetime.min.replace(tzinfo=UTC), reverse=True)
    retained = retained[:max_runs]
    total_bytes = 0
    bounded = []
    for run in retained:
        size = len(json.dumps(run, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        if total_bytes + size > max_bytes:
            continue
        total_bytes += size
        bounded.append(run)
    return {"schema_version": 1, "status": "available" if bounded else "unavailable", "runs": bounded, "run_count": len(bounded), "bytes": total_bytes, "max_bytes": max_bytes, "max_runs": max_runs, "retention_days": retention_days, "deduplication": "product_id/run_id/issued_at/raw_sha256", "limitations": "Bounded archive evidence does not establish forecast skill or local beach impact."}


def load_archive(path: Path) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return bounded_runs([])
    runs = payload.get("runs") if isinstance(payload, dict) else payload
    unique, duplicates = dedupe_runs(runs if isinstance(runs, list) else [])
    result = bounded_runs(unique)
    result["duplicate_count"] = duplicates
    return result


def save_archive(path: Path, run: dict, *, now: dt.datetime | None = None, max_runs: int = DEFAULT_MAX_RUNS, retention_days: int = 90, max_bytes: int = 25 * 1024 * 1024) -> dict:
    existing = load_archive(path)
    runs, _ = dedupe_runs([run, *(existing.get("runs") or [])])
    result = bounded_runs(runs, now, max_runs=max_runs, retention_days=retention_days, max_bytes=max_bytes)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(result, handle, sort_keys=True, indent=2)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return result


def retrieve(archive: dict, *, product_id: str | None = None, geographic_id: str | None = None, variable: str | None = None, begin: dt.datetime | None = None, end: dt.datetime | None = None) -> list[dict]:
    points = []
    for run in archive.get("runs") or []:
        if product_id and run.get("product_id") != product_id:
            continue
        if geographic_id and run.get("geographic_id") != geographic_id:
            continue
        if variable and run.get("variable") != variable:
            continue
        for point in run.get("points") or []:
            valid_at = parse_time(point.get("valid_at"))
            if not valid_at or (begin and valid_at < begin) or (end and valid_at > end):
                continue
            points.append({**point, "run_id": run.get("run_id"), "issued_at": run.get("issued_at"), "product_id": run.get("product_id"), "geographic_id": run.get("geographic_id"), "variable": run.get("variable"), "unit": run.get("unit"), "vertical_datum": run.get("vertical_datum")})
    return sorted(points, key=lambda item: (item["valid_at"], item.get("issued_at") or ""))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default="https://api.weather.gov/gridpoints/GYX/70,49")
    parser.add_argument("--output", type=Path, default=Path("docs/campaign-12h-2/evidence/forecast-archive.json"))
    parser.add_argument("--product-id", default="nws-gyx-grid-70-49-wave-height")
    parser.add_argument("--geographic-id", default="GYX/70,49")
    args = parser.parse_args()
    run = capture_nws_grid(args.url, product_id=args.product_id, geography_id=args.geographic_id)
    result = save_archive(args.output, run)
    print(json.dumps({"captured": run["run_id"], "points": len(run["points"]), "raw_sha256": run["raw_sha256"], "archive": str(args.output), "run_count": result["run_count"], "bytes": result["bytes"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
