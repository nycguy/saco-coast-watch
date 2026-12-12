#!/usr/bin/env python3
"""Build the permission-cleared full historical intelligence products.

The input archives are recovered research artifacts and are never copied into
the repository.  This builder emits compact JSON summaries plus a compressed,
source-preserving CSV export for the qualified NOAA, USGS and NDBC records.
UNE records are intentionally not accepted as an input to this builder.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

UTC = dt.timezone.utc
PORTLAND = "8418150"
CAMP_ELLIS = "432742070225401"
NDBC = "44007"
THRESHOLDS = {"minor": 12.0, "moderate": 13.0, "major": 14.0}
ZERO_FLAGS = {"0,0,0,0", "0,0,0"}


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.strip().replace("Z", "+00:00").replace(" ", "T"))
    except ValueError:
        return None
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed.astimezone(UTC)


def stamp(value: dt.datetime | None) -> str | None:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z") if value else None


def number(value: object) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def median_interval(times: list[dt.datetime], fallback: int = 360) -> int:
    values = [(b - a).total_seconds() for a, b in zip(times, times[1:]) if b > a]
    return int(statistics.median(values)) if values else fallback


def load_portland(root: Path) -> dict:
    observations: dict[dt.datetime, list[dict]] = defaultdict(list)
    predictions: dict[dt.datetime, float] = {}
    source_rows = 0
    quality = Counter()
    flags = Counter()
    for path in sorted(root.glob("????/??/water_level.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for row in payload.get("data", []):
            when, value = parse_time(row.get("t")), number(row.get("v"))
            if not when or value is None:
                continue
            source_rows += 1
            item = {"value": value, "quality": row.get("q"), "flags": row.get("f"), "source": path.relative_to(root).as_posix()}
            observations[when].append(item)
            quality[str(item["quality"])] += 1
            flags[str(item["flags"])] += 1
    for path in sorted(root.glob("????/??/predictions.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for row in payload.get("predictions", []):
            when, value = parse_time(row.get("t")), number(row.get("v"))
            if when and value is not None:
                predictions[when] = value
    unique = {when: rows[0] for when, rows in observations.items()}
    qualified = {when: rows[0] for when, rows in observations.items() if len(rows) == 1 and rows[0]["quality"] == "v" and rows[0]["flags"] in ZERO_FLAGS}
    return {
        "unique": unique,
        "qualified": qualified,
        "predictions": predictions,
        "raw_count": source_rows,
        "duplicate_count": sum(len(rows) - 1 for rows in observations.values() if len(rows) > 1),
        "quality_counts": dict(quality),
        "flag_counts": dict(flags),
    }


def load_camp_ellis(root: Path) -> dict:
    observations: dict[dt.datetime, list[dict]] = defaultdict(list)
    raw_count = 0
    approval = Counter()
    qualifiers = Counter()
    for path in sorted(root.glob("[0-9][0-9][0-9][0-9].json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for feature in payload.get("features", []):
            raw_count += 1
            prop = feature.get("properties") or {}
            when, value = parse_time(prop.get("time")), number(prop.get("value"))
            if not when or value is None:
                continue
            row = {
                "value": value,
                "approval_status": prop.get("approval_status"),
                "qualifier": prop.get("qualifier"),
                "parameter_code": prop.get("parameter_code"),
                "statistic_id": prop.get("statistic_id"),
                "unit": prop.get("unit_of_measure"),
                "site": prop.get("monitoring_location_id"),
                "time_series_id": prop.get("time_series_id"),
                "source": path.relative_to(root).as_posix(),
            }
            observations[when].append(row)
            approval[str(row["approval_status"])] += 1
            qualifiers[str(row["qualifier"])] += 1
    unique = {when: rows[0] for when, rows in observations.items()}
    qualified = {when: rows[0] for when, rows in observations.items() if len(rows) == 1 and rows[0]["approval_status"] == "Approved" and rows[0]["qualifier"] in (None, "")}
    return {
        "unique": unique,
        "qualified": qualified,
        "raw_count": raw_count,
        "duplicate_count": sum(len(rows) - 1 for rows in observations.values() if len(rows) > 1),
        "approval_counts": dict(approval),
        "qualifier_counts": dict(qualifiers),
    }


def threshold_episodes(observed: dict[dt.datetime, dict]) -> list[list[tuple[dt.datetime, float]]]:
    rows = sorted((when, row["value"]) for when, row in observed.items() if row["value"] >= 12.0)
    if not rows:
        return []
    cadence = median_interval(sorted(observed))
    episodes, current = [], []
    for row in rows:
        if current and (row[0] - current[-1][0]).total_seconds() > cadence * 3:
            episodes.append(current)
            current = []
        current.append(row)
    if current:
        episodes.append(current)
    return episodes


def duration_above(rows: list[tuple[dt.datetime, float]], threshold: float, cadence: int) -> float:
    total = 0.0
    for index, (when, value) in enumerate(rows):
        if value < threshold:
            continue
        next_when = rows[index + 1][0] if index + 1 < len(rows) else when + dt.timedelta(seconds=cadence)
        gap = (next_when - when).total_seconds()
        if gap <= cadence * 3:
            total += min(gap, cadence)
    return round(total / 3600, 3)


def nearest_prediction(predictions: dict[dt.datetime, float], when: dt.datetime) -> float | None:
    matches = [(abs((candidate - when).total_seconds()), value) for candidate, value in predictions.items() if abs((candidate - when).total_seconds()) <= 31 * 60]
    return min(matches)[1] if matches else None


def classify_peak(value: float) -> str:
    if value >= 14.0:
        return "major"
    if value >= 13.0:
        return "moderate"
    return "minor"


def build_episode_catalog(portland: dict, camp: dict) -> tuple[list[dict], list[dict], int]:
    cadence = median_interval(sorted(portland["qualified"]))
    raw_episodes = threshold_episodes(portland["qualified"])
    episodes = []
    for index, rows in enumerate(raw_episodes, 1):
        start, end = rows[0][0], rows[-1][0]
        peak_at, peak = max(rows, key=lambda row: row[1])
        prediction = nearest_prediction(portland["predictions"], peak_at)
        local = [(when, item["value"]) for when, item in camp["qualified"].items() if start <= when <= end]
        camp_peak = max(local, key=lambda item: item[1]) if local else None
        episodes.append({
            "id": f"portland-threshold-episode-{index:03d}",
            "event_id": f"portland-threshold-episode-{index:03d}",
            "event_name": "Portland 12 ft MLLW threshold episode",
            "station_id": PORTLAND,
            "datum": "MLLW",
            "severity": classify_peak(peak),
            "threshold_ft_mllw": 12.0,
            "start_at": stamp(start),
            "end_at": stamp(end),
            "peak_at": stamp(peak_at),
            "peak_ft_mllw": round(peak, 3),
            "sample_count": len(rows),
            "sample_interval_seconds": cadence,
            "sampled_duration_hours": duration_above(rows, 12.0, cadence),
            "duration_above_12h": duration_above(rows, 12.0, cadence),
            "duration_above_13h": duration_above(rows, 13.0, cadence),
            "duration_above_14h": duration_above(rows, 14.0, cadence),
            "prediction_at_peak_ft_mllw": round(prediction, 3) if prediction is not None else None,
            "astronomical_tide_at_peak_ft_mllw": round(prediction, 3) if prediction is not None else None,
            "departure_at_peak_ft": round(peak - prediction, 3) if prediction is not None else None,
            "camp_ellis_peak_at": stamp(camp_peak[0]) if camp_peak else None,
            "camp_ellis_native_peak_ft": round(camp_peak[1], 3) if camp_peak else None,
            "camp_ellis_measurement_reference": "USGS source-native gage height; feet above NAVD88, radar label; exact gage-to-MLLW relationship unresolved",
            "datum_comparison_allowed": False,
            "quality_state": "qualified_observed_samples",
            "evidence": {"portland_observation": True, "astronomical_prediction": prediction is not None, "camp_ellis_native_observation": bool(camp_peak)},
            "limitations": ["Descriptive station threshold episode, not a complete storm or impact catalog.", "Sampled durations use a left-endpoint convention; gaps terminate episodes and are not interpolated.", "Camp Ellis native values are not converted or subtracted from Portland MLLW."],
        })
    clusters = []
    members = []
    for episode in episodes:
        start = parse_time(episode["start_at"])
        if clusters and start - parse_time(clusters[-1]["end_at"]) <= dt.timedelta(hours=72):
            clusters[-1]["end_at"] = episode["end_at"]
            clusters[-1]["episode_ids"].append(episode["id"])
            clusters[-1]["peak"] = max(clusters[-1]["peak"], episode["peak_ft_mllw"])
        else:
            cluster = {"id": f"portland-descriptive-cluster-{len(clusters) + 1:03d}", "start_at": episode["start_at"], "end_at": episode["end_at"], "episode_ids": [episode["id"]], "peak": episode["peak_ft_mllw"]}
            clusters.append(cluster)
    for cluster in clusters:
        peak_episode = max((episode for episode in episodes if episode["id"] in cluster["episode_ids"]), key=lambda item: item["peak_ft_mllw"])
        cluster_peak = cluster.pop("peak")
        cluster.update({"peak_at": peak_episode["peak_at"], "peak_ft_mllw": cluster_peak, "threshold_episode_count": len(cluster["episode_ids"]), "classification": classify_peak(cluster_peak), "method": "Descriptive grouping of Portland 12 ft MLLW threshold episodes whose starts are within 72 hours; not storm identity or causal clustering."})
    return episodes, clusters, cadence


def netcdf_number(variable, index: int) -> float | None:
    try:
        value = variable[index]
        if getattr(value, "mask", False):
            return None
        value = float(value)
        return value if math.isfinite(value) and value < 1e20 else None
    except (IndexError, TypeError, ValueError):
        return None


def load_ndbc(root: Path) -> dict:
    try:
        from netCDF4 import Dataset, num2date
    except ImportError as exc:
        raise RuntimeError("NDBC profiling requires netCDF4; install the pinned research dependency") from exc
    records = []
    files = sorted(root.rglob("*.nc"))
    for path in files:
        with Dataset(path) as dataset:
            time_name = "time_waves" if "time_waves" in dataset.variables else "time_wpm_20" if "time_wpm_20" in dataset.variables else None
            height_name = "sea_surface_wave_significant_height"
            if not time_name or height_name not in dataset.variables:
                continue
            times = num2date(dataset.variables[time_name][:], dataset.variables[time_name].units, getattr(dataset.variables[time_name], "calendar", "standard"), only_use_cftime_datetimes=False, only_use_python_datetimes=True)
            height = dataset.variables[height_name]
            peak = dataset.variables.get("sea_surface_wave_period_at_variance_spectral_density_maximum")
            mean = dataset.variables.get("sea_surface_wave_mean_period_from_variance_spectral_density_second_frequency_moment")
            direction = dataset.variables.get("sea_surface_wave_from_direction")
            height_qc = dataset.variables.get(height_name + "_qc")
            for index, value in enumerate(times):
                stamp_value = value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
                h = netcdf_number(height, index)
                if h is None:
                    continue
                records.append({"observed_at": stamp(stamp_value), "significant_wave_height_m": round(h, 6), "peak_period_s": round(netcdf_number(peak, index), 6) if peak is not None and netcdf_number(peak, index) is not None else None, "mean_period_s": round(netcdf_number(mean, index), 6) if mean is not None and netcdf_number(mean, index) is not None else None, "direction_deg": round(netcdf_number(direction, index), 3) if direction is not None and netcdf_number(direction, index) is not None else None, "qc": str(netcdf_number(height_qc, index)) if height_qc is not None and netcdf_number(height_qc, index) is not None else None, "source_file": path.relative_to(root).as_posix()})
    records.sort(key=lambda row: row["observed_at"])
    return {"files": len(files), "records": records}


def write_export(path: Path, portland: dict, camp: dict, ndbc: dict) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = ["source", "station_id", "observed_at", "value", "predicted_value", "departure", "unit", "vertical_reference", "quality_state", "data_role", "source_file", "peak_period_s", "mean_period_s", "direction_deg", "qc"]
    count = 0
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for when, row in sorted(portland["unique"].items()):
            predicted = portland["predictions"].get(when)
            writer.writerow({"source": "NOAA CO-OPS", "station_id": PORTLAND, "observed_at": stamp(when), "value": row["value"], "predicted_value": predicted, "departure": round(row["value"] - predicted, 6) if predicted is not None else None, "unit": "ft", "vertical_reference": "MLLW", "quality_state": "qualified" if when in portland["qualified"] else "retained_not_qualified", "data_role": "measured_observation", "source_file": row["source"]})
            count += 1
        for when, predicted in sorted(portland["predictions"].items()):
            writer.writerow({"source": "NOAA CO-OPS", "station_id": PORTLAND, "observed_at": stamp(when), "value": predicted, "unit": "ft", "vertical_reference": "MLLW", "quality_state": "official_astronomical_prediction", "data_role": "astronomical_prediction", "source_file": "predictions.json"})
            count += 1
        for when, row in sorted(camp["unique"].items()):
            writer.writerow({"source": "USGS", "station_id": CAMP_ELLIS, "observed_at": stamp(when), "value": row["value"], "unit": row["unit"] or "ft", "vertical_reference": "USGS native gage height; feet above NAVD88, radar label", "quality_state": "qualified" if when in camp["qualified"] else "retained_not_qualified", "data_role": "measured_observation", "source_file": row["source"]})
            count += 1
        for row in ndbc["records"]:
            writer.writerow({"source": "NDBC/NCEI", "station_id": NDBC, "observed_at": row["observed_at"], "value": row["significant_wave_height_m"], "unit": "m", "vertical_reference": "offshore surface wave observation", "quality_state": "available_value; variable-specific full QC not asserted", "data_role": "measured_observation", "source_file": row["source_file"], "peak_period_s": row["peak_period_s"], "mean_period_s": row["mean_period_s"], "direction_deg": row["direction_deg"], "qc": row["qc"]})
            count += 1
    return {"path": path.name, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "row_count": count, "compression": "gzip", "columns": columns}


def build(args: argparse.Namespace) -> dict:
    portland = load_portland(args.noaa_root / "raw-archive")
    camp = load_camp_ellis(args.camp_root / "raw-archive")
    ndbc = load_ndbc(args.ndbc_root / "raw-archive")
    episodes, clusters, cadence = build_episode_catalog(portland, camp)
    generated = args.generated_at or dt.datetime.now(UTC).replace(microsecond=0)
    if isinstance(generated, str):
        generated = parse_time(generated)
    export_meta = write_export(args.output / "historical-export.csv.gz", portland, camp, ndbc)
    all_values = [row["value"] for row in portland["unique"].values()]
    qualified_values = [row["value"] for row in portland["qualified"].values()]
    departures = [portland["unique"][when]["value"] - portland["predictions"][when] for when in portland["unique"] if when in portland["predictions"]]
    annual = defaultdict(lambda: {"observation_count": 0, "qualified_observation_count": 0, "maximum_observed_ft_mllw": None, "threshold_episode_count": 0, "cluster_count": 0})
    for when in portland["unique"]:
        item = annual[str(when.year)]
        item["observation_count"] += 1
        item["qualified_observation_count"] += when in portland["qualified"]
        item["maximum_observed_ft_mllw"] = max(item["maximum_observed_ft_mllw"] or -math.inf, portland["unique"][when]["value"])
    for episode in episodes:
        annual[episode["start_at"][:4]]["threshold_episode_count"] += 1
    for cluster in clusters:
        annual[cluster["start_at"][:4]]["cluster_count"] += 1
    monthly = Counter(str(when.month) for when in portland["qualified"])
    seasonal = Counter("winter" if when.month in {12, 1, 2} else "spring" if when.month in {3, 4, 5} else "summer" if when.month in {6, 7, 8} else "fall" for when in portland["qualified"])
    catalog = {
        "schema_version": 2, "product_id": "coastal-intelligence-platform", "catalog_id": "portland-full-historical-v2", "generated_at": stamp(generated),
        "source": {"provider": "NOAA CO-OPS", "station_id": PORTLAND, "datum": "MLLW", "role": "qualified historical observed water levels and astronomical predictions", "archive_sha256": args.noaa_sha256},
        "thresholds_ft_mllw": THRESHOLDS,
        "coverage": {"raw_observation_count": portland["raw_count"], "unique_observation_count": len(portland["unique"]), "qualified_observation_count": len(portland["qualified"]), "prediction_count": len(portland["predictions"]), "start_at": stamp(min(portland["unique"])), "end_at": stamp(max(portland["unique"])), "nominal_sample_interval_seconds": cadence, "threshold_episode_count": len(episodes), "descriptive_cluster_count": len(clusters), "quality_rule": "NOAA q=v and all source data flags zero; duplicates, preliminary and flagged rows remain retained but do not enter the detector."},
        "episodes": episodes, "clusters": clusters,
        "methodology": "A threshold episode is a contiguous qualified Portland period at or above 12.0 ft MLLW; gaps over three nominal intervals terminate it. Clusters group episode starts within 72 hours. Equality counts; no interpolation or cross-datum conversion is performed.",
        "limitations": ["Thresholds are project-specific Portland station benchmarks, not universal NOAA flood categories.", "Episodes and clusters are descriptive and do not establish storm identity, climate trend, return period or local beach impact.", "Camp Ellis remains native USGS gage height and is never numerically compared to Portland MLLW.", "NDBC coverage is partial to available NCEI cmanwx files; missing months are unavailable, not zero observations."],
    }
    stats = {
        "schema_version": 2, "product_id": "coastal-intelligence-platform", "statistics_id": "portland-full-descriptive-v2", "source": catalog["source"], "observation_period": {"start_at": catalog["coverage"]["start_at"], "end_at": catalog["coverage"]["end_at"]}, "coverage": catalog["coverage"],
        "annual": dict(sorted(annual.items())), "monthly_qualified_sample_counts": dict(sorted(monthly.items(), key=lambda item: int(item[0]))), "seasonal_qualified_sample_counts": dict(sorted(seasonal.items())),
        "quantiles_ft_mllw": {"minimum": min(qualified_values), "p05": statistics.quantiles(qualified_values, n=20)[0], "median": statistics.median(qualified_values), "p95": statistics.quantiles(qualified_values, n=20)[18], "maximum": max(qualified_values)},
        "departure_summary_ft": {"sample_count": len(departures), "minimum": min(departures), "maximum": max(departures), "mean": statistics.mean(departures), "median": statistics.median(departures)},
        "camp_ellis": {"raw_feature_count": camp["raw_count"], "unique_timestamp_count": len(camp["unique"]), "qualified_unique_timestamp_count": len(camp["qualified"]), "duplicate_timestamp_count": camp["duplicate_count"], "maximum_native_ft": max(row["value"] for row in camp["unique"].values()), "measurement_reference": "USGS source-native gage height; feet above NAVD88, radar label; exact gage-to-MLLW relationship unresolved"},
        "ndbc": {"station": NDBC, "valid_wave_record_count": len(ndbc["records"]), "file_count": ndbc["files"], "maximum_significant_wave_height_m": max((row["significant_wave_height_m"] for row in ndbc["records"]), default=None), "coverage_role": "offshore observation; not a beach breaking-wave measurement"},
        "limitations": catalog["limitations"] + ["Descriptive statistics do not imply a long-term trend or forecast skill."],
    }
    provenance = {"schema_version": 1, "product_id": "coastal-intelligence-platform", "generated_at": stamp(generated), "sources": [{"provider": "NOAA CO-OPS", "station_id": PORTLAND, "url": "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter", "archive_sha256": args.noaa_sha256, "role": "Portland observations and astronomical predictions in MLLW"}, {"provider": "USGS", "station_id": CAMP_ELLIS, "url": "https://waterdata.usgs.gov/monitoring-location/USGS-432742070225401", "archive_sha256": args.camp_sha256, "role": "Camp Ellis source-native gage height"}, {"provider": "NDBC/NCEI", "station_id": NDBC, "url": "https://www.ndbc.noaa.gov/", "archive_sha256": args.ndbc_sha256, "role": "eligible offshore wave observations"}], "private_inputs": {"une": "not read, not copied, not published; reuse authorization unresolved"}, "export": export_meta, "uncertainty": catalog["limitations"]}
    (args.output / "historical-catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    (args.output / "historical-statistics.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    (args.output / "historical-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    (args.output / "historical-export-manifest.json").write_text(json.dumps({"schema_version": 1, "export": export_meta, "provenance": "data/historical-provenance.json", "restricted_une_included": False, "download": "historical-export.csv.gz"}, indent=2) + "\n", encoding="utf-8")
    return {"portland_unique": len(portland["unique"]), "portland_qualified": len(portland["qualified"]), "predictions": len(portland["predictions"]), "camp_raw": camp["raw_count"], "camp_unique": len(camp["unique"]), "camp_qualified": len(camp["qualified"]), "ndbc_records": len(ndbc["records"]), "episodes": len(episodes), "clusters": len(clusters), "export": export_meta}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--noaa-root", type=Path, required=True)
    parser.add_argument("--camp-root", type=Path, required=True)
    parser.add_argument("--ndbc-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--generated-at", default="2026-12-12T00:00:00Z")
    parser.add_argument("--noaa-sha256", default="692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b")
    parser.add_argument("--camp-sha256", default="ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7")
    parser.add_argument("--ndbc-sha256", default="49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    print(json.dumps(build(args), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
