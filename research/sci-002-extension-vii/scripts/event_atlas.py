#!/usr/bin/env python3
"""Build a compact fixed-window Portland/Camp Ellis event atlas.

The script consumes private, already-qualified archive materialized locally by
the research workflow. It never converts Camp Ellis native NAVD88 and never
uses Camp Ellis values for Portland threshold classification.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path


def parse_time(value: str) -> dt.datetime:
    if "T" in value:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    return dt.datetime.strptime(value, "%Y-%m-%d %H:%M")


def load_noaa(root: Path):
    observed = {}
    predicted = {}
    source_files = []
    for path in sorted(root.glob("*/*/water_level.json")):
        source_files.append(str(path))
        for row in json.loads(path.read_text()).get("data", []):
            try:
                observed[parse_time(row["t"])] = (
                    float(row["v"]), row.get("f", ""), row.get("q"),
                    float(row["s"]) if row.get("s") not in (None, "") else None,
                )
            except (KeyError, TypeError, ValueError):
                continue
    for path in sorted(root.glob("*/*/predictions.json")):
        for row in json.loads(path.read_text()).get("predictions", []):
            try:
                predicted[parse_time(row["t"])] = float(row["v"])
            except (KeyError, TypeError, ValueError):
                continue
    return observed, predicted, source_files


def load_usgs(root: Path):
    rows = []
    for path in sorted(root.glob("*.json")):
        if path.name == "manifest.json":
            continue
        for feature in json.loads(path.read_text()).get("features", []):
            props = feature.get("properties", {})
            try:
                rows.append((
                    parse_time(props["time"]), float(props["value"]),
                    props.get("approval_status"), props.get("qualifier"),
                ))
            except (KeyError, TypeError, ValueError):
                continue
    return sorted(rows)


def durations(rows, threshold):
    runs, run, previous = [], [], None
    for row in rows:
        if row[1] >= threshold and (previous is None or (row[0] - previous).total_seconds() <= 720):
            run.append(row)
        else:
            if run:
                runs.append(run)
            run = [row] if row[1] >= threshold else []
        previous = row[0] if row[1] >= threshold else None
    if run:
        runs.append(run)
    hours = sum((run[-1][0] - run[0][0]).total_seconds() / 3600 + 0.1 for run in runs)
    return round(hours, 2), len(runs)


def fixed_window(start, end, observed, predicted, usgs):
    rows = []
    for timestamp, (value, flags, quality, uncertainty) in observed.items():
        if start <= timestamp < end:
            rows.append((timestamp, value, predicted.get(timestamp), flags, quality, uncertainty))
    rows.sort()
    valid = [row for row in rows if row[3] == "0,0,0,0"]
    # Windows are half-open [start, end), so the 6-minute denominator is the
    # number of intervals, not the number of inclusive endpoints.
    expected = max(0, int((end - start).total_seconds() / 360))
    peak = max(valid, key=lambda row: row[1]) if valid else None
    gaps = [
        round((right[0] - left[0]).total_seconds() / 60)
        for left, right in zip(valid, valid[1:])
        if (right[0] - left[0]).total_seconds() > 720
    ]
    native = [row for row in usgs if start <= row[0] < end]
    native_peak = max(native, key=lambda row: row[1]) if native else None
    return {
        "window_utc": [start.isoformat() + "Z", end.isoformat() + "Z"],
        "expected_6min_samples": expected,
        "observed_rows_returned": len(rows),
        "quality_valid_rows": len(valid),
        "coverage_fraction": round(len(valid) / expected, 6) if expected else None,
        "missing_or_nonqualified_rows": len(rows) - len(valid),
        "gaps_over_12min_count": len(gaps),
        "max_gap_minutes": max(gaps) if gaps else 0,
        "portland_peak": (
            {
                "time_utc": peak[0].isoformat() + "Z",
                "observed_ft_mllw": peak[1],
                "predicted_ft_mllw_same_timestamp": peak[2],
                "departure_ft": round(peak[1] - peak[2], 3) if peak[2] is not None else None,
                "quality_flag": peak[3],
                "quality_code": peak[4],
            }
            if peak else None
        ),
        "portland_threshold_duration_hours": {
            str(threshold): durations(valid, threshold) for threshold in (12, 13, 14)
        },
        "camp_ellis_native": (
            {
                "time_utc": native_peak[0].isoformat() + "Z",
                "gage_height_ft_native": native_peak[1],
                "approval_status": native_peak[2],
                "qualifier": native_peak[3],
            }
            if native_peak else None
        ),
        "camp_ellis_rows": len(native),
    }


def build_atlas(noaa_root: Path, usgs_root: Path):
    observed, predicted, noaa_files = load_noaa(noaa_root)
    usgs = load_usgs(usgs_root)
    windows = {
        "january_2018_noreaster": ("2018-01-03T00:00", "2018-01-07T00:00"),
        "march_2018_noreaster": ("2018-03-01T00:00", "2018-03-06T00:00"),
        "december_2022_storm_window": ("2022-12-21T00:00", "2022-12-28T00:00"),
        "january_2024_storm_window": ("2024-01-08T00:00", "2024-01-16T00:00"),
        "january_10_2024_fixed_window": ("2024-01-10T00:00", "2024-01-11T00:00"),
        "january_13_2024_fixed_window": ("2024-01-13T00:00", "2024-01-14T00:00"),
    }
    fixed = {
        name: fixed_window(parse_time(start), parse_time(end), observed, predicted, usgs)
        for name, (start, end) in windows.items()
    }
    return {
        "method": {
            "station": "NOAA CO-OPS 8418150 Portland",
            "datum": "MLLW",
            "timezone": "GMT/UTC source timestamps",
            "thresholds_ft_mllw": {"minor": 12, "moderate": 13, "major": 14},
            "quality_rule": "f==0,0,0,0; missing/nonqualified breaks; 6-minute interval; gaps >12 minutes break duration",
            "departure": "observed minus same-timestamp astronomical prediction",
            "camp_ellis_rule": "native gage height retained separately; no Portland threshold or datum transfer",
        },
        "source_coverage": {
            "noaa_monthly_files": len(noaa_files),
            "noaa_observation_rows": len(observed),
            "noaa_prediction_rows": len(predicted),
            "usgs_camp_ellis_rows": len(usgs),
            "usgs_year_files": len(list(usgs_root.glob("*.json"))) - 1,
        },
        "fixed_windows": fixed,
        "prior_qualified_catalogue": {
            "portland_threshold_episode_count": 98,
            "portland_72h_cluster_count": 54,
            "source": "DATA-003 reproduction manifest and previously qualified archive",
            "use": "reconciled inventory; fixed windows above are independently recomputed here",
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--noaa-root", type=Path, required=True)
    parser.add_argument("--usgs-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(build_atlas(args.noaa_root, args.usgs_root), indent=2) + "\n")


if __name__ == "__main__":
    main()
