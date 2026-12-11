#!/usr/bin/env python3
"""Profile UNE-style CSV files without changing raw source files."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def parse_time(value: str):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def profile(path: Path) -> dict:
    raw = path.read_bytes()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = list(reader)
    timestamp = next((h for h in ("timestamp", "time", "datetime", "Date Time", "date") if h in headers), None)
    times = [parse_time(row[timestamp]) for row in rows if timestamp and row.get(timestamp)]
    times = [value for value in times if value is not None]
    intervals = [(b - a).total_seconds() for a, b in zip(times, times[1:])]
    qc = Counter(value for row in rows for key, value in row.items() if key.endswith("_qc") and value)
    return {"path": str(path), "file_name": path.name, "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(), "headers": headers,
            "row_count": len(rows), "timestamp_field": timestamp,
            "first_observation": min(times).isoformat() if times else None,
            "last_observation": max(times).isoformat() if times else None,
            "median_interval_seconds": statistics.median(intervals) if intervals else None,
            "duplicate_timestamps": len(times) - len({t.isoformat() for t in times}),
            "quality_flag_counts": dict(qc), "timezone_aware_timestamps": all(t.tzinfo is not None for t in times) if times else False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, default=Path("research-handoff/qualified/csv-profiles.json"))
    args = parser.parse_args()
    result = [profile(path) for path in args.paths]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"files": len(result), "rows": sum(item["row_count"] for item in result)}, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
