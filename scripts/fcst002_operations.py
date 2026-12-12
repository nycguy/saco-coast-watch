#!/usr/bin/env python3
"""Approval-gated FCST-002 slot, health and artifact-budget coordinator.

This module wraps the existing prospective collector; it does not collect or
interpret scientific data itself.  It supplies the durable per-slot ledger
and conservative resource accounting needed by a future private research
repository.  The ledger is intentionally ordinary JSON so it can be committed
to the private repository's state path or preserved as a private artifact.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import tempfile
from pathlib import Path

UTC = dt.timezone.utc
SCHEMA_VERSION = 1
CADENCE_HOURS = 6
RETENTION_DAYS = 90
MAX_OPPORTUNITIES = 500
MAX_BUNDLE_BYTES = 1 * 1024 * 1024
MAX_ROLLING_ARTIFACT_BYTES = 400 * 1024 * 1024
MAX_RUN_SECONDS = 120
MAX_SOURCE_ATTEMPTS = 8
MAX_RETRY_PER_REQUEST = 1


class OperationsError(RuntimeError):
    """A safe, operator-visible coordination failure."""


def parse_utc(value: str | dt.datetime | None) -> dt.datetime:
    if value is None:
        return dt.datetime.now(UTC).replace(microsecond=0)
    if isinstance(value, dt.datetime):
        result = value
    else:
        text = value.strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        result = dt.datetime.fromisoformat(text)
    if result.tzinfo is None:
        raise OperationsError("timestamps must include an explicit timezone")
    return result.astimezone(UTC).replace(microsecond=0)


def iso(value: dt.datetime | str) -> str:
    return parse_utc(value).isoformat().replace("+00:00", "Z")


def slot_start(value: dt.datetime | str | None = None) -> dt.datetime:
    moment = parse_utc(value)
    return moment.replace(hour=(moment.hour // CADENCE_HOURS) * CADENCE_HOURS,
                         minute=0, second=0, microsecond=0)


def slot_id(value: dt.datetime | str) -> str:
    return f"fcst-002-slot-{slot_start(value).strftime('%Y%m%dT%H%M%SZ')}"


def collection_id(value: dt.datetime | str) -> str:
    return f"fcst-002-{slot_start(value).strftime('%Y%m%dT%H%M%SZ')}"


def expected_slots(start: dt.datetime | str, end: dt.datetime | str) -> list[dict]:
    cursor = slot_start(start)
    finish = parse_utc(end)
    result = []
    while cursor <= finish:
        result.append({"slot_id": slot_id(cursor), "scheduled_at": iso(cursor)})
        cursor += dt.timedelta(hours=CADENCE_HOURS)
    return result


def new_state(now: dt.datetime | str | None = None) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "task": "FCST-002",
        "cadence_hours": CADENCE_HOURS,
        "retention_days": RETENTION_DAYS,
        "caps": {
            "max_opportunities": MAX_OPPORTUNITIES,
            "max_bundle_bytes": MAX_BUNDLE_BYTES,
            "max_rolling_artifact_bytes": MAX_ROLLING_ARTIFACT_BYTES,
            "max_run_seconds": MAX_RUN_SECONDS,
            "max_source_attempts": MAX_SOURCE_ATTEMPTS,
            "max_retry_per_request": MAX_RETRY_PER_REQUEST,
        },
        "created_at": iso(now),
        "slots": [],
        "history": {"expired_slots": 0, "expired_artifact_bytes": 0},
        "resource": {"rolling_artifact_bytes": 0, "rolling_slot_count": 0},
    }


def _canonical_bytes(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _write_json(path: Path, payload: object) -> None:
    _atomic_write(path, json.dumps(payload, sort_keys=True, indent=2).encode("utf-8") + b"\n")


def load_state(path: Path) -> dict:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return new_state()
    except (OSError, json.JSONDecodeError) as exc:
        raise OperationsError(f"ledger is unreadable: {exc}") from exc
    if not isinstance(state, dict) or state.get("task") != "FCST-002":
        raise OperationsError("ledger task or shape is invalid")
    if not isinstance(state.get("slots"), list):
        raise OperationsError("ledger slots must be a list")
    return state


def _refresh_resource(state: dict) -> None:
    slots = state["slots"]
    state["resource"] = {
        "rolling_artifact_bytes": sum(int(item.get("artifact_bytes", 0) or 0) for item in slots),
        "rolling_slot_count": len(slots),
    }


def prune_state(state: dict, now: dt.datetime | str) -> dict:
    cutoff = parse_utc(now) - dt.timedelta(days=RETENTION_DAYS)
    retained = []
    expired_slots = 0
    expired_bytes = 0
    for entry in state["slots"]:
        scheduled = parse_utc(entry.get("scheduled_at"))
        if scheduled >= cutoff:
            retained.append(entry)
        else:
            expired_slots += 1
            expired_bytes += int(entry.get("artifact_bytes", 0) or 0)
    state["slots"] = retained
    history = state.setdefault("history", {})
    history["expired_slots"] = int(history.get("expired_slots", 0) or 0) + expired_slots
    history["expired_artifact_bytes"] = int(history.get("expired_artifact_bytes", 0) or 0) + expired_bytes
    _refresh_resource(state)
    return state


def begin_slot(state: dict, scheduled_at: dt.datetime | str, trigger: str,
               now: dt.datetime | str | None = None) -> dict:
    now_dt = parse_utc(now)
    scheduled = slot_start(scheduled_at)
    identifier = slot_id(scheduled)
    prune_state(state, now_dt)
    for existing in state["slots"]:
        if existing.get("slot_id") == identifier:
            existing["duplicate_attempts"] = int(existing.get("duplicate_attempts", 0) or 0) + 1
            existing.setdefault("duplicate_triggers", []).append(trigger)
            return {"status": "duplicate", "slot_id": identifier, "collection_id": collection_id(scheduled)}
    if state["resource"]["rolling_artifact_bytes"] >= MAX_ROLLING_ARTIFACT_BYTES:
        return {"status": "stopped", "slot_id": identifier, "reason": "rolling_artifact_cap_reached"}
    entry = {
        "slot_id": identifier,
        "collection_id": collection_id(scheduled),
        "scheduled_at": iso(scheduled),
        "trigger": trigger,
        "status": "started",
        "workflow_status": "running",
        "started_at": iso(now_dt),
        "finished_at": None,
        "latency_seconds": None,
        "duplicate_attempts": 0,
        "duplicate_triggers": [],
        "actual_capture": False,
        "eligible_pairs": 0,
        "rejected_pairs": 0,
        "artifact_bytes": 0,
        "artifact_sha256": None,
        "archive_integrity": "pending",
        "source_outcomes": [],
        "stop_reason": None,
        "error_class": None,
    }
    state["slots"].append(entry)
    _refresh_resource(state)
    return {"status": "started", "slot_id": identifier, "collection_id": collection_id(scheduled)}


def artifact_metadata(path: Path) -> dict:
    if not path.is_file():
        raise OperationsError(f"artifact is missing: {path}")
    payload = path.read_bytes()
    size = len(payload)
    if size > MAX_BUNDLE_BYTES:
        raise OperationsError(f"artifact exceeds per-run cap: {size} > {MAX_BUNDLE_BYTES}")
    return {"path": path.as_posix(), "size_bytes": size, "sha256": hashlib.sha256(payload).hexdigest()}


def finish_slot(state: dict, identifier: str, *, status: str, workflow_status: str,
                finished_at: dt.datetime | str | None = None, actual_capture: bool = False,
                eligible_pairs: int = 0, rejected_pairs: int = 0, artifact: dict | None = None,
                archive_integrity: str = "verified", source_outcomes: list | None = None,
                stop_reason: str | None = None, error_class: str | None = None) -> dict:
    allowed = {"completed", "degraded", "failed", "stopped"}
    if status not in allowed:
        raise OperationsError(f"invalid terminal status: {status}")
    matches = [entry for entry in state["slots"] if entry.get("slot_id") == identifier]
    if not matches:
        raise OperationsError(f"slot is not in ledger: {identifier}")
    entry = matches[0]
    if entry.get("status") in allowed:
        return {"status": "duplicate_finalize", "slot_id": identifier, "existing_status": entry["status"]}
    artifact_bytes = int((artifact or {}).get("size_bytes", 0) or 0)
    if artifact_bytes > MAX_BUNDLE_BYTES:
        raise OperationsError("artifact exceeds per-run cap")
    previous_total = state["resource"]["rolling_artifact_bytes"] - int(entry.get("artifact_bytes", 0) or 0)
    if previous_total + artifact_bytes > MAX_ROLLING_ARTIFACT_BYTES:
        entry.update({"status": "stopped", "workflow_status": workflow_status,
                      "finished_at": iso(finished_at), "stop_reason": "rolling_artifact_cap_reached"})
        _refresh_resource(state)
        return {"status": "stopped", "slot_id": identifier, "reason": "rolling_artifact_cap_reached"}
    finished = parse_utc(finished_at)
    started = parse_utc(entry["started_at"])
    entry.update({
        "status": status,
        "workflow_status": workflow_status,
        "finished_at": iso(finished),
        "latency_seconds": max(0, int((finished - started).total_seconds())),
        "actual_capture": bool(actual_capture),
        "eligible_pairs": int(eligible_pairs),
        "rejected_pairs": int(rejected_pairs),
        "artifact_bytes": artifact_bytes,
        "artifact_sha256": (artifact or {}).get("sha256"),
        "archive_integrity": archive_integrity,
        "source_outcomes": source_outcomes or [],
        "stop_reason": stop_reason,
        "error_class": error_class,
    })
    _refresh_resource(state)
    return {"status": status, "slot_id": identifier, "artifact_bytes": artifact_bytes}


def health_snapshot(state: dict, *, now: dt.datetime | str | None = None, window_hours: int = 24) -> dict:
    end = parse_utc(now)
    start = end - dt.timedelta(hours=window_hours)
    expected = expected_slots(start, end)
    entries = {item.get("slot_id"): item for item in state["slots"]}
    observed = [entries[item["slot_id"]] for item in expected if item["slot_id"] in entries]
    missing = [item["slot_id"] for item in expected if item["slot_id"] not in entries]
    terminal = {"completed", "degraded", "failed", "stopped"}
    successes = [item for item in observed if item.get("workflow_status") == "success"]
    captures = [item for item in observed if item.get("actual_capture") and item.get("status") in {"completed", "degraded"}]
    failures = 0
    for item in reversed(state["slots"]):
        if item.get("status") in {"failed", "stopped"}:
            failures += 1
        elif item.get("status") in terminal:
            break
    healthy = not missing and not any(item.get("status") in {"failed", "stopped"} for item in observed)
    return {
        "schema_version": SCHEMA_VERSION,
        "task": "FCST-002",
        "as_of": iso(end),
        "window_start": iso(start),
        "window_end": iso(end),
        "cadence_hours": CADENCE_HOURS,
        "expected_slots": expected,
        "expected_slot_count": len(expected),
        "observed_slot_count": len(observed),
        "missing_slots": missing,
        "workflow_success_count": len(successes),
        "actual_capture_count": len(captures),
        "eligible_pair_count": sum(int(item.get("eligible_pairs", 0) or 0) for item in observed),
        "rejected_pair_count": sum(int(item.get("rejected_pairs", 0) or 0) for item in observed),
        "duplicate_attempts": sum(int(item.get("duplicate_attempts", 0) or 0) for item in state["slots"]),
        "consecutive_failures": failures,
        "archive_integrity_failures": sum(item.get("archive_integrity") not in {"verified", "pending"} for item in state["slots"]),
        "rolling_artifact_bytes": state["resource"]["rolling_artifact_bytes"],
        "rolling_slot_count": state["resource"]["rolling_slot_count"],
        "status": "healthy" if healthy else "degraded",
        "scientific_status": "insufficient_sample",
    }


@contextlib.contextmanager
def locked_state(state_dir: Path):
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = state_dir / "ledger.lock"
    try:
        descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(descriptor, str(os.getpid()).encode("ascii"))
        os.close(descriptor)
    except FileExistsError as exc:
        raise OperationsError("another FCST-002 ledger operation is running") from exc
    path = state_dir / "ledger.json"
    try:
        state = load_state(path)
        yield state, path
    finally:
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass


def _write_health(state_dir: Path, state: dict, now: str | None = None) -> dict:
    health = health_snapshot(state, now=now)
    _write_json(state_dir / "health.json", health)
    return health


def cli() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("begin", "finish", "health", "reconcile"))
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--slot-at")
    parser.add_argument("--slot-id")
    parser.add_argument("--trigger", default="manual")
    parser.add_argument("--now")
    parser.add_argument("--status", choices=("completed", "degraded", "failed", "stopped"))
    parser.add_argument("--workflow-status", choices=("success", "failure"), default="success")
    parser.add_argument("--artifact", type=Path)
    parser.add_argument("--actual-capture", action="store_true")
    parser.add_argument("--eligible-pairs", type=int, default=0)
    parser.add_argument("--rejected-pairs", type=int, default=0)
    parser.add_argument("--stop-reason")
    args = parser.parse_args()
    try:
        with locked_state(args.state_dir) as (state, path):
            now = parse_utc(args.now)
            if args.command == "begin":
                result = begin_slot(state, args.slot_at or now, args.trigger, now)
            elif args.command == "finish":
                artifact = artifact_metadata(args.artifact) if args.artifact else None
                result = finish_slot(state, args.slot_id, status=args.status, workflow_status=args.workflow_status,
                                     finished_at=now, actual_capture=args.actual_capture,
                                     eligible_pairs=args.eligible_pairs, rejected_pairs=args.rejected_pairs,
                                     artifact=artifact, archive_integrity="verified" if artifact else "missing",
                                     stop_reason=args.stop_reason)
            elif args.command == "reconcile":
                prune_state(state, now)
                result = {"status": "reconciled", "slot_count": len(state["slots"])}
            else:
                prune_state(state, now)
                result = _write_health(args.state_dir, state, args.now)
            prune_state(state, now)
            _write_json(path, state)
            if args.command != "health":
                _write_health(args.state_dir, state, args.now)
        print(json.dumps(result, sort_keys=True))
        return 0 if result.get("status") not in {"stopped"} else 2
    except OperationsError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(cli())
