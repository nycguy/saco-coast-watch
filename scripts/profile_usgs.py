#!/usr/bin/env python3
"""Profile USGS OGC API GeoJSON chunks without altering source files."""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path


def profile(path: Path) -> dict:
    payload = json.loads(path.read_text())
    features = payload.get("features", [])
    rows = [f.get("properties", {}) for f in features]
    times = []
    for row in rows:
        value = row.get("time")
        if value:
            try:
                times.append(datetime.fromisoformat(value.replace("Z", "+00:00")))
            except ValueError:
                pass
    times.sort()
    intervals = [(b-a).total_seconds() for a,b in zip(times, times[1:])]
    return {
        "path": str(path), "file": path.name, "bytes": path.stat().st_size,
        "feature_count": len(features), "unique_times": len({t.isoformat() for t in times}),
        "first": times[0].isoformat() if times else None, "last": times[-1].isoformat() if times else None,
        "median_interval_seconds": statistics.median(intervals) if intervals else None,
        "max_gap_seconds": max(intervals) if intervals else None,
        "value_min": min((float(r["value"]) for r in rows if r.get("value") not in (None, "")), default=None),
        "value_max": max((float(r["value"]) for r in rows if r.get("value") not in (None, "")), default=None),
        "approval_status": dict(Counter(r.get("approval_status") for r in rows)),
        "qualifiers": dict(Counter(str(r.get("qualifiers")) for r in rows)),
        "statistic_ids": sorted({r.get("statistic_id") for r in rows}),
        "units": sorted({r.get("unit") for r in rows}),
        "time_series_ids": sorted({r.get("time_series_id") for r in rows}),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, default=Path("research-handoff/qualified/usgs-camp-ellis-profile.json"))
    args = parser.parse_args()
    result = [profile(path) for path in args.paths]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"chunks": len(result), "features": sum(r["feature_count"] for r in result)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
