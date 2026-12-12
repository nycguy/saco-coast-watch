#!/usr/bin/env python3
"""Profile recovered UNE CSV archives without publishing source values.

The profiler is intentionally source-preserving.  It emits counts, coverage,
schema, QC and timestamp evidence, but never copies measurement values into
the report.  Daily and monthly exports are profiled separately because the
UNE archive contains overlapping representations of the same observations.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

STATIONS = {
    "Spotter_RamIsland", "Spotter_BiddefordPool", "Ram_Island",
    "Radar_RamIsland", "Marsh", "BlueSonde_JordanPoint",
    "BlueSonde_OOB", "BlueSonde_WoodIsland", "BlueSonde_GRB",
}
TIMESTAMP_FIELDS = ("timestamp", "time", "datetime", "date_time", "Date Time", "date")
QC_MEANINGS = {"1": "good", "2": "not_checked", "3": "suspect", "4": "bad", "9": "missing"}


def parse_timestamp(value: str | None) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        value = value.strip().replace("Z", "+00:00")
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def station_for(path: Path) -> str:
    return next((part for part in path.parts if part in STATIONS), path.parent.name)


def file_family(path: Path) -> str:
    return "monthly" if path.name.startswith("month_") else "daily" if re.match(r"^\d{4}-\d{2}-\d{2}\.csv$", path.name) else "other"


def variable_headers(headers: list[str], timestamp_field: str | None) -> list[str]:
    return [h for h in headers if h and h != timestamp_field and not h.endswith("_qc")]


def metadata_map(metadata_root: Path | None, observation_roots: list[Path] | None = None) -> tuple[dict[str, dict], dict[str, dict]]:
    units: dict[str, dict] = {}
    stations: dict[str, dict] = {}
    if not metadata_root:
        return units, stations
    registry = metadata_root / "documentation" / "STATION-REGISTRY.json"
    if registry.exists():
        data = json.loads(registry.read_text(encoding="utf-8"))
        for station in data.get("stations", []):
            station_id = station.get("station_id")
            if station_id:
                stations[station_id] = {
                    "name": station.get("station_name"),
                    "coordinates": station.get("coordinates"),
                    "deployment_location": station.get("deployment_location"),
                    "instrument": station.get("instrument"),
                    "source": station.get("source"),
                    "attribution": station.get("attribution"),
                    "historical_coverage": station.get("historical_coverage"),
                    "known_bad_periods": station.get("known_bad_periods", []),
                    "corrections": station.get("corrections", []),
                }
            for variable in station.get("variables", []) + station.get("columns", []):
                if not isinstance(variable, dict):
                    continue
                column = variable.get("column")
                if column:
                    units.setdefault(station_id, {})[column] = {
                        "what": variable.get("what"),
                        "units": variable.get("units"),
                        "source": variable.get("source"),
                        "notes": variable.get("notes", []),
                        "site_variable": variable.get("site_variable"),
                    }
    for root in observation_roots or []:
        for metadata_path in root.rglob("metadata.json"):
            try:
                data = json.loads(metadata_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            station_id = data.get("station_id")
            if not station_id:
                continue
            stations.setdefault(station_id, {
                "name": data.get("name"),
                "coordinates": {"latitude": data.get("lat"), "longitude": data.get("lon"), "crs": "WGS84"},
                "deployment_location": data.get("place"),
                "instrument": data.get("instrument"),
                "source": data.get("source"),
                "attribution": None,
                "historical_coverage": data.get("coverage"),
                "known_bad_periods": data.get("bad", []),
                "corrections": [],
            })
            for variable in data.get("variables", data.get("columns", [])):
                if not isinstance(variable, dict):
                    continue
                column = variable.get("column")
                if column:
                    units.setdefault(station_id, {})[column] = {
                        "what": variable.get("what"),
                        "units": variable.get("units"),
                        "source": variable.get("source"),
                        "notes": variable.get("notes", []),
                        "site_variable": variable.get("site_variable"),
                    }
            if station_id == "Radar_RamIsland" and not data.get("columns"):
                for column, description, native_units in (
                    ("wave_height_m", "Radar-estimated significant wave height", "m"),
                    ("peak_period_s", "Radar-estimated peak wave period", "s"),
                    ("wave_direction_deg", "Radar-estimated mean direction of strongest waves", "degrees"),
                    ("wind_ok", "Wind sufficiency indicator", "boolean indicator"),
                    ("rain_ok", "Rain sufficiency indicator", "boolean indicator"),
                ):
                    units.setdefault(station_id, {})[column] = {
                        "what": description, "units": native_units,
                        "source": "SeaSignal radar_waves export", "notes": [], "site_variable": None,
                    }
    return units, stations


def profile_file(path: Path, station: str, units: dict[str, dict]) -> tuple[dict, dict[str, set[str]]]:
    raw = path.read_bytes()
    family = file_family(path)
    field_counts: dict[str, Counter] = defaultdict(Counter)
    qc_counts: dict[str, Counter] = defaultdict(Counter)
    timestamps: list[datetime] = []
    malformed_timestamps = 0
    naive_timestamps = 0
    rows = 0
    extra_columns = 0
    duplicate_rows = 0
    duplicate_timestamps: dict[str, str] = {}
    seen_rows: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        timestamp_field = next((candidate for candidate in TIMESTAMP_FIELDS if candidate in headers), None)
        variables = variable_headers(headers, timestamp_field)
        for row in reader:
            rows += 1
            if None in row:
                extra_columns += 1
                continue
            stamp_raw = row.get(timestamp_field) if timestamp_field else None
            stamp = parse_timestamp(stamp_raw)
            if not stamp:
                malformed_timestamps += 1
                if isinstance(stamp_raw, str) and stamp_raw.strip() and "+" not in stamp_raw and "Z" not in stamp_raw:
                    naive_timestamps += 1
                continue
            key = stamp.isoformat().replace("+00:00", "Z")
            fingerprint = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if key in seen_rows:
                duplicate_rows += 1
                duplicate_timestamps[key] = "exact" if seen_rows[key] == fingerprint else "conflict"
            else:
                seen_rows[key] = fingerprint
            timestamps.append(stamp)
            for variable in variables:
                value = row.get(variable)
                if value is None or not str(value).strip():
                    field_counts[variable]["missing"] += 1
                else:
                    field_counts[variable]["nonmissing"] += 1
                    try:
                        float(str(value).strip())
                        field_counts[variable]["numeric"] += 1
                    except ValueError:
                        field_counts[variable]["non_numeric"] += 1
                qc = row.get(variable + "_qc")
                qc_key = str(qc).strip() if qc is not None and str(qc).strip() else "missing_flag"
                qc_counts[variable][QC_MEANINGS.get(qc_key, qc_key)] += 1
    timestamps.sort()
    intervals = [(b - a).total_seconds() for a, b in zip(timestamps, timestamps[1:]) if b > a]
    return {
        "station_id": station,
        "file": path.name,
        "family": family,
        "relative_path": str(path),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "rows": rows,
        "headers": headers,
        "timestamp_field": timestamp_field,
        "timestamp_rows": len(timestamps),
        "malformed_timestamps": malformed_timestamps,
        "naive_timestamps": naive_timestamps,
        "extra_column_rows": extra_columns,
        "duplicate_rows": duplicate_rows,
        "duplicate_timestamp_kinds": dict(Counter(duplicate_timestamps.values())),
        "first_utc": timestamps[0].isoformat().replace("+00:00", "Z") if timestamps else None,
        "last_utc": timestamps[-1].isoformat().replace("+00:00", "Z") if timestamps else None,
        "median_interval_seconds": median(intervals) if intervals else None,
        "variables": {variable: {
            "units": units.get(station, {}).get(variable, {}).get("units"),
            "description": units.get(station, {}).get(variable, {}).get("what"),
            "source": units.get(station, {}).get(variable, {}).get("source"),
            "notes": units.get(station, {}).get(variable, {}).get("notes", []),
            "nonmissing": field_counts[variable]["nonmissing"],
            "missing": field_counts[variable]["missing"],
            "numeric": field_counts[variable]["numeric"],
            "non_numeric": field_counts[variable]["non_numeric"],
            "qc": dict(qc_counts[variable]),
        } for variable in variables},
    }, {family: set(seen_rows)}


def qualify(roots: list[Path], metadata_root: Path | None) -> dict:
    units, station_metadata = metadata_map(metadata_root, roots)
    files: list[dict] = []
    timestamps: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for root in roots:
        for path in sorted(root.rglob("*.csv")):
            station = station_for(path)
            profile, by_family = profile_file(path, station, units)
            files.append(profile)
            for family, values in by_family.items():
                timestamps[station][family].update(values)
    station_summary = {}
    for station in sorted(set(item["station_id"] for item in files)):
        items = [item for item in files if item["station_id"] == station]
        families = {}
        for family in sorted({item["family"] for item in items}):
            family_items = [item for item in items if item["family"] == family]
            starts = [item["first_utc"] for item in family_items if item["first_utc"]]
            ends = [item["last_utc"] for item in family_items if item["last_utc"]]
            families[family] = {
                "file_count": len(family_items),
                "rows": sum(item["rows"] for item in family_items),
                "timestamp_rows": sum(item["timestamp_rows"] for item in family_items),
                "unique_timestamps": len(timestamps[station][family]),
                "start_utc": min(starts) if starts else None,
                "end_utc": max(ends) if ends else None,
            }
        daily = timestamps[station].get("daily", set())
        monthly = timestamps[station].get("monthly", set())
        daily_datetimes = sorted(datetime.fromisoformat(value.replace("Z", "+00:00")) for value in daily)
        daily_intervals = [(b - a).total_seconds() for a, b in zip(daily_datetimes, daily_datetimes[1:]) if b > a]
        daily_median_interval = median(daily_intervals) if daily_intervals else None
        daily_gaps = [value for value in daily_intervals if daily_median_interval and value > daily_median_interval * 1.5]
        families["overlap"] = {
            "daily_monthly_timestamp_overlap": len(daily & monthly),
            "daily_only_timestamps": len(daily - monthly),
            "monthly_only_timestamps": len(monthly - daily),
        }
        families["daily_quality_timing"] = {
            "unique_timestamps": len(daily),
            "median_interval_seconds": daily_median_interval,
            "gap_count_gt_1_5x_median": len(daily_gaps),
            "largest_gap_seconds": max(daily_gaps) if daily_gaps else None,
        }
        variable_summary: dict[str, dict] = {}
        for item in items:
            for variable, details in item["variables"].items():
                bucket = variable_summary.setdefault(variable, {
                    "units": details["units"], "description": details["description"],
                    "source": details["source"], "files": 0, "rows": 0,
                    "nonmissing": 0, "missing": 0, "numeric": 0, "non_numeric": 0,
                    "qc": Counter(),
                })
                bucket["files"] += 1
                bucket["rows"] += item["rows"]
                for key in ("nonmissing", "missing", "numeric", "non_numeric"):
                    bucket[key] += details[key]
                bucket["qc"].update(details["qc"])
        for details in variable_summary.values():
            details["qc"] = dict(details["qc"])
        station_summary[station] = {
            "metadata": station_metadata.get(station, {}),
            "files": len(items),
            "rows": sum(item["rows"] for item in items),
            "families": families,
            "variables": variable_summary,
        }
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_value_policy": "Measurement values are not emitted; this report contains structural, coverage, QC and metadata evidence only.",
        "stations": station_summary,
        "files": files,
        "limitations": [
            "Counts include source-native rows before any station-specific bad-period filtering.",
            "A daily/monthly overlap is evidence of duplicate delivery representations, not independent observations.",
            "QC meanings are taken from recovered UNE documentation; flag 1 is the only candidate for a verified value.",
            "No datum conversion, unit conversion, calibration, spatial interpolation or flood-threshold comparison is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("roots", nargs="+", type=Path)
    parser.add_argument("--metadata-root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = qualify(args.roots, args.metadata_root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"stations": len(report["stations"]), "files": len(report["files"]), "output": str(args.out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
