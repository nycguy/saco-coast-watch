#!/usr/bin/env python3
"""Aggregate deterministic profiles for acquired UNE CSV priority archives."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median


def parse_time(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError):
        return None


def profile_file(path: Path, station: str) -> dict:
    raw = path.read_bytes()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = list(reader)
    timestamp = next((h for h in ("timestamp", "time", "datetime", "Date Time", "date") if h in headers), None)
    times = [parse_time(row.get(timestamp)) for row in rows] if timestamp else []
    times = [value for value in times if value is not None]
    times.sort()
    intervals = [(b - a).total_seconds() for a, b in zip(times, times[1:]) if b > a]
    qc = Counter(value for row in rows for key, value in row.items() if key.endswith("_qc") and value)
    return {"station": station, "file": path.name, "path": str(path), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(), "headers": headers,
            "row_count": len(rows), "timestamp_field": timestamp,
            "first_observation": min(times).isoformat() if times else None,
            "last_observation": max(times).isoformat() if times else None,
            "median_interval_seconds": median(intervals) if intervals else None,
            "duplicate_timestamps": len(times) - len({t.isoformat() for t in times}),
            "quality_flag_counts": dict(qc),
            "timezone_aware_timestamps": all(t.tzinfo is not None for t in times) if times else False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("roots", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, default=Path("phase2-analysis/une-profiles.json"))
    args = parser.parse_args()
    files = []
    for root in args.roots:
        for path in root.rglob("*.csv"):
            station = next((part for part in path.parts if part in {"Spotter_RamIsland", "Spotter_BiddefordPool", "Ram_Island", "Radar_RamIsland", "Marsh", "BlueSonde_JordanPoint", "BlueSonde_OOB", "BlueSonde_WoodIsland", "BlueSonde_GRB"}), path.parent.name)
            files.append(profile_file(path, station))
    by_station = defaultdict(list)
    for item in files:
        by_station[item["station"]].append(item)
    summary = {}
    for station, items in sorted(by_station.items()):
        times = [parse_time(item["first_observation"]) for item in items if item["first_observation"]]
        ends = [parse_time(item["last_observation"]) for item in items if item["last_observation"]]
        summary[station] = {"file_count": len(items), "bytes": sum(item["bytes"] for item in items),
                            "rows": sum(item["row_count"] for item in items),
                            "duplicate_timestamps_reported": sum(item["duplicate_timestamps"] for item in items),
                            "start": min(times).isoformat() if times else None,
                            "end": max(ends).isoformat() if ends else None,
                            "intervals": dict(Counter(str(item["median_interval_seconds"]) for item in items)),
                            "timezone_aware_files": sum(item["timezone_aware_timestamps"] for item in items),
                            "quality_flags": dict(sum((Counter(item["quality_flag_counts"]) for item in items), Counter()))}
    result = {"schema_version": 1, "files": files, "stations": summary,
              "limitations": ["Profiles preserve raw file identity and do not convert units or qualify values. Files without quality columns are not promoted to qualified observations."]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"files": len(files), "rows": sum(item["row_count"] for item in files), "stations": len(summary)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
