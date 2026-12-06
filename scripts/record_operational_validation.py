#!/usr/bin/env python3
"""Record a durable, low-noise 72-hour data-delivery validation sample."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

UTC = dt.timezone.utc
WINDOW_HOURS = 72
RETENTION_DAYS = 30


def parse_time(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return parsed.astimezone(UTC) if parsed.tzinfo else None
    except ValueError:
        return None


def age_minutes(stamp, now):
    parsed = parse_time(stamp)
    return None if parsed is None else round((now - parsed).total_seconds() / 60, 2)


def evaluate_manifest(manifest, now, max_manifest_age=30):
    violations = []
    if not isinstance(manifest, dict) or manifest.get("manifest_schema_version") != 1:
        return {"status": "invalid", "violations": ["manifest is missing schema_version 1"], "manifest_age_minutes": None, "datasets": {}}
    manifest_age = age_minutes(manifest.get("published_at"), now)
    if manifest_age is None:
        violations.append("manifest published_at is missing or malformed")
    elif manifest_age < -5:
        violations.append("manifest is future-dated")
    elif manifest_age > max_manifest_age:
        violations.append(f"manifest is {manifest_age:.2f} minutes old (limit {max_manifest_age})")
    datasets = {}
    for logical, metadata in (manifest.get("datasets") or {}).items():
        age = age_minutes(metadata.get("generated_at"), now) if isinstance(metadata, dict) else None
        limit = float(metadata.get("max_age_minutes", 0)) if isinstance(metadata, dict) else 0
        datasets[logical] = {"generated_at": metadata.get("generated_at") if isinstance(metadata, dict) else None, "age_minutes": age, "max_age_minutes": limit}
        if age is None:
            violations.append(f"{logical}: generated_at is missing or malformed")
        elif age < -5:
            violations.append(f"{logical}: timestamp is future-dated")
        elif age > limit:
            violations.append(f"{logical}: {age:.2f} minutes old (limit {limit:g})")
    if not datasets:
        violations.append("manifest has no datasets")
    return {"status": "healthy" if not violations else "stale", "violations": violations, "manifest_age_minutes": manifest_age, "datasets": datasets}


def build_record(manifest, now, previous=None, max_manifest_age=30):
    result = evaluate_manifest(manifest, now, max_manifest_age)
    record = {
        "checked_at": now.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "trigger": os.environ.get("GITHUB_EVENT_NAME", "local"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "status": result["status"],
        "manifest": {
            "publication_id": manifest.get("publication_id") if isinstance(manifest, dict) else None,
            "published_at": manifest.get("published_at") if isinstance(manifest, dict) else None,
            "age_minutes": result["manifest_age_minutes"],
        },
        "datasets": result["datasets"],
        "violations": result["violations"],
        "recovery_event": None,
        "check_interval_minutes": None,
        "publication_interval_minutes": None,
    }
    if previous:
        previous_checked = parse_time(previous.get("checked_at"))
        if previous_checked:
            record["check_interval_minutes"] = round((now - previous_checked).total_seconds() / 60, 2)
        previous_published = parse_time((previous.get("manifest") or {}).get("published_at"))
        current_published = parse_time((manifest or {}).get("published_at"))
        if previous_published and current_published and current_published != previous_published:
            record["publication_interval_minutes"] = round((current_published - previous_published).total_seconds() / 60, 2)
        if previous.get("status") != "healthy" and result["status"] == "healthy":
            record["recovery_event"] = "delivery recovered after a prior validation violation"
    return record


def fetch_manifest(base):
    request = urllib.request.Request(base.rstrip("/") + "/manifest.json", headers={"Accept": "application/json", "User-Agent": "SacoCast operational validation"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def load_history(path):
    if not path or not Path(path).is_file():
        return {"schema_version": 1, "validation_window_hours": WINDOW_HOURS, "entries": []}
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {"schema_version": 1, "validation_window_hours": WINDOW_HOURS, "entries": []}
    except (OSError, json.JSONDecodeError):
        return {"schema_version": 1, "validation_window_hours": WINDOW_HOURS, "entries": []}


def run(base, history_path, output, now=None, max_manifest_age=30):
    now = now or dt.datetime.now(UTC)
    history = load_history(history_path)
    entries = [item for item in history.get("entries", []) if isinstance(item, dict)]
    manifest = fetch_manifest(base)
    previous = entries[-1] if entries else None
    record = build_record(manifest, now, previous, max_manifest_age)
    cutoff = now - dt.timedelta(days=RETENTION_DAYS)
    entries = [item for item in entries if (parse_time(item.get("checked_at")) or now) >= cutoff]
    entries.append(record)
    document = {"schema_version": 1, "validation_window_hours": WINDOW_HOURS, "retention_days": RETENTION_DAYS, "entries": entries}
    Path(output).write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, sort_keys=True))
    return 0 if record["status"] == "healthy" else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("--history")
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-manifest-age-minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        raise SystemExit(run(args.base, args.history, args.output, max_manifest_age=args.max_manifest_age_minutes))
    except Exception as error:
        now = dt.datetime.now(UTC)
        fallback = {"schema_version": 1, "validation_window_hours": WINDOW_HOURS, "retention_days": RETENTION_DAYS, "entries": [{"checked_at": now.replace(microsecond=0).isoformat().replace("+00:00", "Z"), "trigger": os.environ.get("GITHUB_EVENT_NAME", "local"), "status": "unavailable", "manifest": {}, "datasets": {}, "violations": [type(error).__name__ + ": validation request failed"], "recovery_event": None, "check_interval_minutes": None, "publication_interval_minutes": None}]}
        Path(args.output).write_text(json.dumps(fallback, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(fallback["entries"][-1], sort_keys=True))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
