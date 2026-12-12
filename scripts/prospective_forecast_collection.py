#!/usr/bin/env python3
"""Run one bounded, non-production FCST-002 collection attempt.

The runner is intentionally manual-activation only.  GitHub Actions schedules
are owned by the default branch in this repository, so this module must not be
used to add a production or research cron to ``main``.  A run captures native
issued forecasts and observations into a private, atomically-written directory
and emits a compact, permission-cleared evidence file for the research branch.

The runner is conservative by design:

* six-hour cadence is a declared collection contract, not an implicit sleep;
* one retry per request, bounded response/request/total-byte budgets and a
  monotonic execution deadline are enforced;
* raw responses are retained separately from normalized data and are never
  published by this module;
* 90-day rolling retention, 500 forecast-run, 25 MiB normalized and 20 MiB
  raw caps are enforced before persistence;
* a lock, atomic replacement, deduplication and an independent checksum ledger
  make interrupted runs recoverable without silently replacing good data;
* source failures degrade the collection and may stop it; they never become
  zeros or synthetic observations.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import re
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from scripts.forecast_archive import normalize_nws_grid, parse_time
    from scripts.forecast_verification import compatible
except ModuleNotFoundError:  # direct ``python scripts/...py`` execution
    from forecast_archive import normalize_nws_grid, parse_time
    from forecast_verification import compatible

UTC = dt.timezone.utc
SCHEMA_VERSION = 1
CADENCE_HOURS = 6
RETENTION_DAYS = 90
MAX_FORECAST_RUNS = 500
MAX_NORMALIZED_BYTES = 25 * 1024 * 1024
MAX_RAW_BYTES = 20 * 1024 * 1024
MAX_RESPONSE_BYTES = 512 * 1024
MAX_REQUESTS = 8
MAX_EXECUTION_SECONDS = 120
MAX_CONSECUTIVE_FAILURES = 3
ONE_RETRY = 1
MAX_CHUNK_BYTES = 20 * 1024 * 1024

NWS_GRID_URL = "https://api.weather.gov/gridpoints/GYX/70,49"
NWS_RR9_URL = "https://api.weather.gov/products/types/RR9/locations/GYX/latest"
NOAA_COOPS_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
NERACOOS_B01_URL = "https://data.neracoos.org/erddap/tabledap/B01_waves.csv?time,wave_height&time>=now-1day"


class CollectionError(RuntimeError):
    """A source-specific failure that is safe to record in evidence."""


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def canonical_bytes(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def atomic_json(path: Path, payload: object) -> None:
    atomic_write(path, json.dumps(payload, sort_keys=True, indent=2).encode("utf-8") + b"\n")


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", value).strip("-.") or "source"


def chunk_manifest(payload: bytes, chunk_bytes: int = MAX_CHUNK_BYTES) -> list[dict]:
    if chunk_bytes <= 0 or chunk_bytes > MAX_CHUNK_BYTES:
        raise ValueError("chunk_bytes must be positive and no larger than 20 MiB")
    return [
        {"index": index, "size_bytes": len(chunk), "sha256": sha256_bytes(chunk)}
        for index, start in enumerate(range(0, len(payload), chunk_bytes))
        for chunk in (payload[start : start + chunk_bytes],)
    ]


def _read_response(response, max_bytes: int) -> bytes:
    declared = response.headers.get("Content-Length")
    if declared and int(declared) > max_bytes:
        raise CollectionError("response exceeds conservative byte cap")
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = response.read(min(64 * 1024, max_bytes - total + 1))
        if not chunk:
            return b"".join(chunks)
        total += len(chunk)
        if total > max_bytes:
            raise CollectionError("response exceeds conservative byte cap")
        chunks.append(chunk)


def fetch_bounded(url: str, *, max_bytes: int = MAX_RESPONSE_BYTES, timeout: float = 15,
                  retries: int = ONE_RETRY, opener=urlopen) -> tuple[bytes, dt.datetime, int]:
    if not isinstance(url, str) or not url.startswith("https://"):
        raise CollectionError("source URL must be HTTPS")
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            request = Request(url, headers={
                "User-Agent": "SacoCast-FCST-002/1.0 (+https://github.com/nycguy/saco-coast-watch)",
                "Accept": "application/json, text/csv, application/geo+json",
            })
            with opener(request, timeout=timeout) as response:
                return _read_response(response, max_bytes), dt.datetime.now(UTC), attempt + 1
        except (HTTPError, URLError, TimeoutError, OSError, CollectionError, ValueError) as exc:
            last_error = exc
            if attempt < retries:
                continue
    raise CollectionError(f"request failed after {retries + 1} attempt(s): {last_error}")


def parse_rr9(payload: dict, raw: bytes, source_url: str, retrieved_at: dt.datetime,
              *, point_name: str = "CAMP_ELLIS_SPLASHOVER") -> dict:
    if not isinstance(payload, dict):
        raise CollectionError("RR9 response is not an object")
    props = payload.get("properties") if isinstance(payload.get("properties"), dict) else payload
    text = props.get("productText") if isinstance(props, dict) else None
    issued = parse_time(props.get("issuanceTime")) if isinstance(props, dict) else None
    product_id = payload.get("id") or props.get("id")
    if not isinstance(text, str) or not issued or not isinstance(product_id, str):
        raise CollectionError("RR9 response lacks product text, issuance time or product id")
    header = re.search(rf"^\.E\s+{re.escape(point_name)}\s+\d{{4}}\s+Z\s+DH(?P<hour>\d{{2}})", text, re.MULTILINE)
    if not header:
        raise CollectionError(f"RR9 point {point_name} is missing")
    values: list[float] = []
    after = text[header.end() :]
    for line in after.splitlines():
        if line.startswith(":") or (line.startswith(".E ") and values):
            if values:
                break
            continue
        match = re.match(r"^\.E\d+\s+(.*)$", line.strip())
        if not match:
            continue
        for token in match.group(1).split("/"):
            try:
                value = float(token.strip())
            except ValueError:
                continue
            if math.isfinite(value):
                values.append(value)
    if not values:
        raise CollectionError("RR9 point has no finite values")
    start = issued.replace(hour=int(header.group("hour")), minute=0, second=0, microsecond=0)
    if start > issued + dt.timedelta(hours=1):
        start -= dt.timedelta(days=1)
    raw_hash = sha256_bytes(raw)
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": f"nws-gyx-rr9-camp-ellis:{product_id}",
        "product_id": "nws-gyx-rr9-camp-ellis-total-water",
        "source_revision": product_id,
        "geographic_id": "CAMP_ELLIS_SPLASHOVER",
        "nominal_cycle_at": iso(start),
        "issued_at": iso(issued),
        "first_captured_at": iso(retrieved_at),
        "publication_at": iso(retrieved_at),
        "capture_kind": "realtime",
        "unit": "ft",
        "vertical_datum": "MLLW",
        "model_station_coordinates": None,
        "geographic_match_evidence": "NWS Gray RR9 native point named CAMP_ELLIS_SPLASHOVER; native total water in ft MLLW.",
        "points": [
            {"valid_at": iso(start + dt.timedelta(hours=index)), "valid_end": iso(start + dt.timedelta(hours=index + 1)),
             "value": value, "quality_flags": [], "native_valid_time": None}
            for index, value in enumerate(values)
        ],
        "source_url": source_url,
        "raw_sha256": raw_hash,
        "variable": "total_water",
        "source_identity": "National Weather Service|RR9|KGYX",
        "station_identity": point_name,
        "provenance": {"provider": "National Weather Service", "retrieved_at": iso(retrieved_at), "parser": "prospective_forecast_collection.parse_rr9"},
        "limitations": "RR9 does not expose tide, surge, setup or runup components; no observation pairing is implied.",
    }


def parse_noaa_coops(payload: dict, raw: bytes, source_url: str, retrieved_at: dt.datetime,
                     *, station: str = "8418150") -> list[dict]:
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise CollectionError("NOAA CO-OPS response lacks a data array")
    metadata = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    station_id = str(metadata.get("id") or station)
    raw_hash = sha256_bytes(raw)
    output: list[dict] = []
    seen: set[str] = set()
    for row in payload["data"]:
        if not isinstance(row, dict):
            continue
        stamp = row.get("t")
        try:
            observed = dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
            value = float(row.get("v"))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(value) or observed.isoformat() in seen:
            continue
        seen.add(observed.isoformat())
        quality = row.get("q") or "unknown"
        output.append({
            "schema_version": SCHEMA_VERSION,
            "observation_id": f"noaa-coops-{station_id}:{iso(observed)}",
            "station_id": station_id,
            "source_identity": f"NOAA CO-OPS|{station_id}",
            "source_url": source_url,
            "geographic_id": f"NOAA-COOPS-{station_id}",
            "variable": "water_level",
            "unit": "ft",
            "vertical_datum": "MLLW",
            "observed_at": iso(observed),
            "retrieved_at": iso(retrieved_at),
            "value": value,
            "quality_status": "provisional" if quality == "p" else "source_flagged",
            "source_quality_flag": quality,
            "source_flags": row.get("f"),
            "raw_sha256": raw_hash,
            "provenance": {"provider": "NOAA CO-OPS", "station": station_id, "retrieved_at": iso(retrieved_at)},
        })
    if not output:
        raise CollectionError("NOAA CO-OPS response has no usable observations")
    return output


def _load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return default


def _retain(items: list[dict], *, time_key: str, now: dt.datetime, max_items: int) -> list[dict]:
    cutoff = now - dt.timedelta(days=RETENTION_DAYS)
    fresh = []
    for item in items:
        stamp = parse_time(item.get(time_key)) if isinstance(item, dict) else None
        if stamp and stamp >= cutoff:
            fresh.append(item)
    fresh.sort(key=lambda item: parse_time(item.get(time_key)) or dt.datetime.min.replace(tzinfo=UTC), reverse=True)
    return fresh[:max_items]


def dedupe(items: list[dict], keys: tuple[str, ...]) -> tuple[list[dict], int]:
    seen: set[tuple] = set()
    result: list[dict] = []
    duplicates = 0
    for item in items:
        identity = tuple(item.get(key) for key in keys)
        if identity in seen:
            duplicates += 1
            continue
        seen.add(identity)
        result.append(item)
    return result, duplicates


def pair_inventory(forecasts: list[dict], observations: list[dict]) -> dict:
    pairs: list[dict] = []
    for forecast in forecasts:
        for observation in observations:
            ok, reason = compatible(forecast, observation)
            pairs.append({
                "forecast_run_id": forecast.get("run_id"),
                "forecast_product_id": forecast.get("product_id"),
                "observation_id": observation.get("observation_id"),
                "observation_source": observation.get("source_identity"),
                "status": "eligible_candidate" if ok else "rejected",
                "reason": reason,
            })
            if len(pairs) >= 2000:
                return {"schema_version": SCHEMA_VERSION, "candidate_count": len(pairs), "eligible_count": sum(p["status"] == "eligible_candidate" for p in pairs), "pairs": pairs, "truncated": True}
    return {"schema_version": SCHEMA_VERSION, "candidate_count": len(pairs), "eligible_count": sum(p["status"] == "eligible_candidate" for p in pairs), "pairs": pairs, "truncated": False}


def _file_ledger(root: Path, paths: list[Path]) -> dict:
    files = {}
    for path in paths:
        relative = path.relative_to(root).as_posix()
        payload = path.read_bytes()
        files[relative] = {"size_bytes": len(payload), "sha256": sha256_bytes(payload)}
    return {"schema_version": SCHEMA_VERSION, "files": dict(sorted(files.items()))}


def verify_collection(root: Path) -> dict:
    ledger = _load_json(root / "checksums.json", {})
    results = []
    if not isinstance(ledger, dict) or not isinstance(ledger.get("files"), dict):
        return {"schema_version": SCHEMA_VERSION, "status": "failed", "reason": "checksum ledger missing or malformed", "files": []}
    for relative, expected in ledger["files"].items():
        path = root / relative
        if not path.is_file():
            results.append({"path": relative, "status": "missing"})
            continue
        payload = path.read_bytes()
        actual = {"size_bytes": len(payload), "sha256": sha256_bytes(payload)}
        results.append({"path": relative, "status": "verified" if actual == expected else "mismatch", "expected": expected, "actual": actual})
    ok = bool(results) and all(item["status"] == "verified" for item in results)
    return {"schema_version": SCHEMA_VERSION, "status": "verified" if ok else "failed", "verified_file_count": sum(item["status"] == "verified" for item in results), "files": results}


def _acquire_lock(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    lock = root / ".collection.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode("ascii"))
        os.close(fd)
    except FileExistsError as exc:
        raise CollectionError("another collection is already running") from exc
    return lock


def _coops_url(now: dt.datetime) -> str:
    day = now.strftime("%Y%m%d")
    # CO-OPS accepts a UTC day for this product.  The response contains only
    # measurements that have actually been posted, so using the current day
    # does not invent future observations and avoids the API's 400 response for
    # a timestamp-shaped end_date.
    return f"{NOAA_COOPS_URL}?product=water_level&application=SacoCast-FCST-002&begin_date={day}&end_date={day}&datum=MLLW&station=8418150&time_zone=gmt&units=english&format=json"


def run_collection(output_dir: Path, *, include_neracoos: bool = False, opener=urlopen,
                   now: dt.datetime | None = None, monotonic=time.monotonic) -> dict:
    started = now or dt.datetime.now(UTC)
    start_mono = monotonic()
    lock = _acquire_lock(output_dir)
    raw_dir = output_dir / "raw"
    forecasts_path = output_dir / "forecasts.json"
    observations_path = output_dir / "observations.json"
    try:
        forecasts_payload = _load_json(forecasts_path, {"runs": []})
        observations_payload = _load_json(observations_path, {"observations": []})
        forecasts = list(forecasts_payload.get("runs") or []) if isinstance(forecasts_payload, dict) else []
        observations = list(observations_payload.get("observations") or []) if isinstance(observations_payload, dict) else []
        outcomes: list[dict] = []
        raw_entries: list[dict] = []
        request_count = 0
        raw_bytes = 0
        consecutive_failures = 0
        stop_reason = None

        source_specs = [
            {"source_id": "NWS-GYX-GRID-70-49-WAVE", "role": "issued_forecast", "url": NWS_GRID_URL, "kind": "grid"},
            {"source_id": "NWS-GYX-RR9-CAMP-ELLIS", "role": "issued_forecast", "url": NWS_RR9_URL, "kind": "rr9"},
            {"source_id": "NOAA-COOPS-8418150-OBS", "role": "observation", "url": _coops_url(started), "kind": "coops"},
        ]
        if include_neracoos:
            source_specs.append({"source_id": "NERACOOS-B01-WAVES", "role": "observation", "url": NERACOOS_B01_URL, "kind": "neracoos_csv"})
        else:
            outcomes.append({"source_id": "NERACOOS-B01-WAVES", "role": "observation", "status": "not_attempted", "reason": "optional LIVE-001 handoff; source-specific ERDDAP path is not enabled in the default bounded capture"})

        for spec in source_specs:
            if request_count >= MAX_REQUESTS or monotonic() - start_mono >= MAX_EXECUTION_SECONDS:
                stop_reason = "execution_or_request_cap_reached"
                break
            request_count += ONE_RETRY + 1
            try:
                raw, retrieved_at, attempts = fetch_bounded(spec["url"], opener=opener)
                if raw_bytes + len(raw) > MAX_RAW_BYTES:
                    stop_reason = "raw_storage_cap_reached"
                    break
                raw_bytes += len(raw)
                filename = f"{safe_name(spec['source_id'])}-{sha256_bytes(raw)[:16]}.bin"
                raw_path = raw_dir / filename
                atomic_write(raw_path, raw)
                raw_entries.append({"source_id": spec["source_id"], "path": f"raw/{filename}", "retrieved_at": iso(retrieved_at), "size_bytes": len(raw), "sha256": sha256_bytes(raw), "chunks": chunk_manifest(raw), "attempts": attempts})
                if spec["kind"] == "grid":
                    # Reuse the exact retrieved bytes/time for deterministic provenance.
                    run = normalize_nws_grid(json.loads(raw.decode("utf-8")), raw, spec["url"], retrieved_at)
                    forecasts.append(run)
                    item_count = len(run.get("points") or [])
                elif spec["kind"] == "rr9":
                    run = parse_rr9(json.loads(raw.decode("utf-8")), raw, spec["url"], retrieved_at)
                    forecasts.append(run)
                    item_count = len(run.get("points") or [])
                elif spec["kind"] == "coops":
                    rows = parse_noaa_coops(json.loads(raw.decode("utf-8")), raw, spec["url"], retrieved_at)
                    observations.extend(rows)
                    item_count = len(rows)
                else:
                    # LIVE-001's NERACOOS adapter owns ERDDAP schema and QC parsing.
                    # Do not guess a CSV schema here; preserve an explicit outcome.
                    raise CollectionError("NERACOOS ERDDAP response requires the LIVE-001 adapter and is not normalized by FCST-002")
                outcomes.append({"source_id": spec["source_id"], "role": spec["role"], "status": "available", "url": spec["url"], "retrieved_at": iso(retrieved_at), "raw_sha256": sha256_bytes(raw), "raw_size_bytes": len(raw), "normalized_item_count": item_count, "attempts": attempts})
                consecutive_failures = 0
            except (CollectionError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                consecutive_failures += 1
                outcomes.append({"source_id": spec["source_id"], "role": spec["role"], "status": "unavailable" if "request failed" in str(exc) else "malformed", "url": spec["url"], "reason": str(exc), "attempts": min(ONE_RETRY + 1, request_count)})
                if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                    stop_reason = "consecutive_source_failures"
                    break

        forecasts, forecast_duplicates = dedupe(forecasts, ("product_id", "run_id", "issued_at", "raw_sha256"))
        observations, observation_duplicates = dedupe(observations, ("source_identity", "observation_id", "observed_at", "raw_sha256"))
        forecasts = _retain(forecasts, time_key="issued_at", now=started, max_items=MAX_FORECAST_RUNS)
        observations = _retain(observations, time_key="observed_at", now=started, max_items=MAX_FORECAST_RUNS * 20)
        pairs = pair_inventory(forecasts, observations)
        normalized = {"forecasts": forecasts, "observations": observations, "pair_inventory": pairs}
        normalized_bytes = len(canonical_bytes(normalized))
        if normalized_bytes > MAX_NORMALIZED_BYTES:
            stop_reason = "normalized_storage_cap_reached"
            # Preserve prior bounded data; the newly acquired raw evidence remains auditable.
            forecasts = _retain(_load_json(forecasts_path, {"runs": []}).get("runs", []), time_key="issued_at", now=started, max_items=MAX_FORECAST_RUNS)
            observations = _retain(_load_json(observations_path, {"observations": []}).get("observations", []), time_key="observed_at", now=started, max_items=MAX_FORECAST_RUNS * 20)
            pairs = pair_inventory(forecasts, observations)
            normalized = {"forecasts": forecasts, "observations": observations, "pair_inventory": pairs}
            normalized_bytes = len(canonical_bytes(normalized))
        atomic_json(forecasts_path, {"schema_version": SCHEMA_VERSION, "runs": forecasts, "run_count": len(forecasts), "retention_days": RETENTION_DAYS, "max_runs": MAX_FORECAST_RUNS})
        atomic_json(observations_path, {"schema_version": SCHEMA_VERSION, "observations": observations, "observation_count": len(observations), "retention_days": RETENTION_DAYS})
        atomic_json(output_dir / "pair-inventory.json", pairs)
        finished = now or dt.datetime.now(UTC)
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "task": "FCST-002",
            "collection_id": f"fcst-002-{started.strftime('%Y%m%dT%H%M%SZ')}",
            "started_at": iso(started),
            "finished_at": iso(finished),
            "cadence_hours": CADENCE_HOURS,
            "retention_days": RETENTION_DAYS,
            "caps": {"max_forecast_runs": MAX_FORECAST_RUNS, "max_normalized_bytes": MAX_NORMALIZED_BYTES, "max_raw_bytes": MAX_RAW_BYTES, "max_response_bytes": MAX_RESPONSE_BYTES, "max_requests": MAX_REQUESTS, "max_execution_seconds": MAX_EXECUTION_SECONDS, "retry_count": ONE_RETRY},
            "status": "stopped" if stop_reason else ("degraded" if any(item.get("status") not in {"available", "not_attempted"} for item in outcomes) else "completed"),
            "stop_reason": stop_reason,
            "actual_capture": any(item.get("status") == "available" for item in outcomes),
            "request_count_budgeted": request_count,
            "raw_bytes": raw_bytes,
            "normalized_bytes": normalized_bytes,
            "forecast_run_count": len(forecasts),
            "observation_count": len(observations),
            "deduplicated_forecast_runs": forecast_duplicates,
            "deduplicated_observations": observation_duplicates,
            "source_outcomes": outcomes,
            "raw_files": raw_entries,
            "recovery": {"mode": "bounded_previous_archive_preserved_on_cap_or_failure", "last_known_good": "not synthesized; only prior native records are retained"},
            "scientific_gate": {"eligible_pair_count": pairs.get("eligible_count", 0), "accuracy_claim": False, "reason": "no accuracy claim before independent event-level sample requirements pass"},
            "production_protection": "No main, production schedule, Worker/D1, subscriber, notification, Pages or acceptance-monitoring changes.",
        }
        atomic_json(output_dir / "collection-manifest.json", manifest)
        ledger_paths = [forecasts_path, observations_path, output_dir / "pair-inventory.json", output_dir / "collection-manifest.json", *[output_dir / entry["path"] for entry in raw_entries]]
        ledger = _file_ledger(output_dir, ledger_paths)
        atomic_json(output_dir / "checksums.json", ledger)
        verification = verify_collection(output_dir)
        atomic_json(output_dir / "verification.json", verification)
        evidence = {"schema_version": SCHEMA_VERSION, "task": "FCST-002", "collection_manifest": manifest, "forecasts": forecasts, "observations": observations, "pair_inventory": pairs, "verification": verification}
        atomic_json(output_dir / "evidence.json", evidence)
        return {"manifest": manifest, "verification": verification, "evidence_path": str(output_dir / "evidence.json")}
    finally:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("work/fcst-002-capture"))
    parser.add_argument("--evidence-file", type=Path)
    parser.add_argument("--include-neracoos", action="store_true")
    args = parser.parse_args()
    result = run_collection(args.output_dir, include_neracoos=args.include_neracoos)
    if args.evidence_file:
        atomic_write(args.evidence_file, (args.output_dir / "evidence.json").read_bytes())
    print(json.dumps({"task": "FCST-002", "status": result["manifest"]["status"], "actual_capture": result["manifest"]["actual_capture"], "verification": result["verification"]["status"], "forecast_runs": result["manifest"]["forecast_run_count"], "observations": result["manifest"]["observation_count"], "eligible_pairs": result["manifest"]["scientific_gate"]["eligible_pair_count"], "evidence": result["evidence_path"]}, sort_keys=True))
    return 0 if result["verification"]["status"] == "verified" and result["manifest"]["actual_capture"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
