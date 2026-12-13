#!/usr/bin/env python3
"""Independent, dependency-free NDBC benchmark and raw-input gate.

The current package intentionally consumes a sanitized qualified summary. It
does not manufacture record-level QC counts when the private NetCDF/profile
bytes cannot be materialized. If a record-level JSON/CSV is supplied later,
the same module can validate required variables and finite values, but raw
NetCDF parsing is kept as an explicit dependency gate rather than silently
falling back to summary numbers.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
from pathlib import Path
from typing import Any


EXPECTED_UNITS = {"WVHT": "m", "DPD": "s", "APD": "s", "MWD": "degrees"}


def parse_utc(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_summary(data: dict[str, Any]) -> dict[str, Any]:
    windows = data["storm_windows"]
    assert len(windows) == 2
    total = 0
    maxima = []
    for row in windows:
        start = parse_utc(row["window_start_utc"])
        end = parse_utc(row["window_end_utc"])
        peak_time = parse_utc(row["max_significant_wave_height_utc"])
        assert start < peak_time < end
        count = int(row["wave_records"])
        assert count > 0
        height = float(row["max_significant_wave_height_m"])
        period = float(row["max_peak_period_s"])
        assert math.isfinite(height) and height > 0
        assert math.isfinite(period) and period > 0
        total += count
        maxima.append(height)
    assert total == 95
    assert max(maxima) == 6.9816198349
    assert data["prior_qualified_january_record_count"] == 1485
    assert data["raw_record_level"] is False
    for variable, expected in EXPECTED_UNITS.items():
        assert data["variables_expected"][variable]["unit"] == expected
    assert data["qualified_counts"]["qc1"] is None
    assert data["qualified_counts"]["qc3"] is None
    return {
        "storm_window_count": len(windows),
        "storm_window_record_count": total,
        "highest_significant_wave_height_m": max(maxima),
        "prior_qualified_january_record_count": data["prior_qualified_january_record_count"],
        "variable_units_validated": EXPECTED_UNITS,
        "record_level_qc_recomputed": False,
        "record_level_missingness_recomputed": False,
    }


def inspect_tabular_records(path: Path) -> dict[str, Any]:
    """Validate a supplied CSV/JSON record-level extract without guessing QC."""
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as handle:
            records = list(csv.DictReader(handle))
    else:
        records = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(records, dict):
            records = records.get("records", [])
    assert isinstance(records, list)
    required = {"WVHT", "DPD", "APD", "MWD"}
    present = set(records[0]) if records else set()
    missing = sorted(required - present)
    finite_counts = {}
    for variable in sorted(required & present):
        count = 0
        for row in records:
            value = row.get(variable)
            if value not in (None, "", "MM", "NaN"):
                if math.isfinite(float(value)):
                    count += 1
        finite_counts[variable] = count
    return {
        "record_count": len(records),
        "required_variables_present": sorted(required & present),
        "required_variables_missing": missing,
        "finite_value_counts": finite_counts,
        "qc1_count": sum(str(r.get("QC1", "")).strip() == "1" for r in records),
        "qc3_count": sum(str(r.get("QC3", "")).strip() == "3" for r in records),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--records", type=Path)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = {"summary_validation": validate_summary(data)}
    if args.records:
        result["record_level_validation"] = inspect_tabular_records(args.records)
    else:
        result["record_level_validation"] = {
            "status": "blocked",
            "reason": "Exact private NDBC NetCDF/profile bytes were not materialized; accessible inputs contain qualified summaries only.",
            "qc1_count": None,
            "qc3_count": None,
            "missingness_by_variable": None,
        }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
