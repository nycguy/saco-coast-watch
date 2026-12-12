#!/usr/bin/env python3
"""Summarize actual wave-source files without filling missing observations."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def read_table(path: Path) -> tuple[list[str], list[list[Any]]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    return document["table"]["columnNames"], document["table"]["rows"]


def numeric(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def summarize_json(path: Path, value_field: str) -> dict[str, Any]:
    columns, raw_rows = read_table(path)
    rows = [dict(zip(columns, row)) for row in raw_rows]
    values = [numeric(row.get(value_field)) for row in rows]
    values = [value for value in values if value is not None]
    return {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(rows),
        "valid_value_rows": len(values),
        "time_start_utc": rows[0].get("time") if rows else None,
        "time_end_utc": rows[-1].get("time") if rows else None,
        "value_field": value_field,
        "value_min": min(values) if values else None,
        "value_max": max(values) if values else None,
        "missing_value_rows": len(rows) - len(values),
    }


def summarize_ndbc(path: Path) -> dict[str, Any]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines()[2:]:
        parts = line.split()
        if len(parts) >= 19:
            rows.append(parts)
    values = [numeric(row[8]) for row in rows if row[8] != "MM"]
    values = [value for value in values if value is not None]
    return {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(rows),
        "valid_wave_height_rows": len(values),
        "wave_height_field": "WVHT",
        "value_min_m": min(values) if values else None,
        "value_max_m": max(values) if values else None,
        "missing_wave_height_rows": len(rows) - len(values),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.input_root
    result = {
        "schema_version": 1,
        "qualification_id": "WAVE-001",
        "retrieved_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "status": "actual_representative_records_qualified",
        "sources": [
            summarize_json(root / "B01_waves.json", "significant_wave_height"),
            summarize_json(root / "B01_met.json", "wind_speed"),
            summarize_json(root / "UNE_SPOT_32787C.json", "significantWaveHeight"),
            summarize_json(root / "UNE_SPOT_32905C.json", "significantWaveHeight"),
            summarize_ndbc(root / "ndbc-44007.txt"),
        ],
        "quality_policy": [
            "Preserve nulls as missing; do not coerce them to zero.",
            "Use source-native units and timestamps; no datum conversion applies to wave height.",
            "B01 depth metadata is zero/unusable in the retrieved table and is not treated as bathymetry.",
            "UNE Spotter records are public ERDDAP observations with source-specific licensing and are not released as a public SacoCast operational dataset by this checkpoint.",
            "NDBC 44007 is an offshore reference record; it is not a Camp Ellis nearshore observation."
        ]
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
