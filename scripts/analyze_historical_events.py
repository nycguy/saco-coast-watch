#!/usr/bin/env python3
"""Build source-preserving Portland/Camp Ellis historical products.

Portland is retained in MLLW. Camp Ellis is retained as native USGS gage
height with the source label ``feet above NAVD88, radar`` recorded as source
metadata, but the exact gage-to-MLLW relationship remains unresolved. The
analysis never subtracts the two elevations.

The catalog distinguishes individual six-minute threshold episodes from a
transparent 72-hour incident cluster. Event detection uses Portland records
whose NOAA quality code is verified and whose data flags are all zero. All
records, including preliminary and flagged records, remain in the normalized
source product for audit.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

UTC = dt.timezone.utc
THRESHOLDS = (12.0, 13.0, 14.0)
CAMP_REFERENCE = "USGS source label: feet above NAVD88, radar; exact gage reference relationship unresolved"


def parse_time(value: str) -> dt.datetime:
    value = value.replace("Z", "+00:00")
    if " " in value and "T" not in value:
        value = value.replace(" ", "T")
    parsed = dt.datetime.fromisoformat(value)
    # NOAA requests explicitly use GMT, but its JSON timestamps are offset-free.
    # Never let the host machine's local timezone affect reproducibility.
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def stamp(value: dt.datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def load_portland(root: Path):
    observations = defaultdict(list)
    predicted = {}
    flags = {}
    quality_counts = Counter()
    flag_counts = Counter()
    for path in sorted(root.glob("????/??/water_level.json")):
        payload = json.loads(path.read_text())
        for row in payload.get("data", []):
            try:
                timestamp = parse_time(row["t"])
                value = float(row["v"])
            except (KeyError, TypeError, ValueError):
                continue
            q = row.get("q")
            flag = row.get("f")
            observations[timestamp].append({"value": value, "q": q, "f": flag, "source": str(path)})
            quality_counts[str(q)] += 1
            flag_counts[str(flag)] += 1
            flags[timestamp] = {"f": flag, "q": q}
    for path in sorted(root.glob("????/??/predictions.json")):
        payload = json.loads(path.read_text())
        for row in payload.get("predictions", []):
            try:
                predicted[parse_time(row["t"])] = float(row["v"])
            except (KeyError, TypeError, ValueError):
                continue
    all_values = {timestamp: rows[0]["value"] for timestamp, rows in observations.items()}
    eligible = {
        timestamp: rows[0]["value"]
        for timestamp, rows in observations.items()
        if len(rows) == 1 and rows[0].get("q") == "v" and rows[0].get("f") in {"0,0,0,0", "0,0,0"}
    }
    return all_values, eligible, predicted, flags, {
        "raw_observation_count": sum(len(rows) for rows in observations.values()),
        "unique_observation_timestamps": len(observations),
        "duplicate_timestamp_count": sum(len(rows) - 1 for rows in observations.values() if len(rows) > 1),
        "conflicting_duplicate_timestamp_count": sum(1 for rows in observations.values() if len({row["value"] for row in rows}) > 1),
        "quality_counts": dict(quality_counts),
        "flag_counts": dict(flag_counts),
    }


def load_camp_ellis(root: Path):
    observations = defaultdict(list)
    quality_counts = Counter()
    qualifier_counts = Counter()
    raw_count = 0
    for path in sorted(root.glob("[0-9][0-9][0-9][0-9].json")):
        payload = json.loads(path.read_text())
        for feature in payload.get("features", []):
            raw_count += 1
            prop = feature.get("properties", {})
            try:
                timestamp = parse_time(prop["time"])
                value = float(prop["value"])
            except (KeyError, TypeError, ValueError):
                continue
            row = {"value": value, "approval_status": prop.get("approval_status"),
                   "qualifier": prop.get("qualifier"), "parameter_code": prop.get("parameter_code"),
                   "statistic_id": prop.get("statistic_id"), "unit": prop.get("unit_of_measure"),
                   "site": prop.get("monitoring_location_id"), "time_series_id": prop.get("time_series_id"),
                   "source": str(path)}
            observations[timestamp].append(row)
            quality_counts[str(row["approval_status"])] += 1
            qualifier_counts[str(row["qualifier"])] += 1
    selected = {timestamp: rows[0] for timestamp, rows in observations.items()}
    qualified = {
        timestamp: rows[0]
        for timestamp, rows in observations.items()
        if len(rows) == 1 and rows[0].get("approval_status") == "Approved" and rows[0].get("qualifier") in (None, "")
    }
    return selected, qualified, {
        "raw_observation_count": raw_count,
        "unique_observation_timestamps": len(observations),
        "duplicate_timestamp_count": sum(len(rows) - 1 for rows in observations.values() if len(rows) > 1),
        "conflicting_duplicate_timestamp_count": sum(1 for rows in observations.values() if len({row["value"] for row in rows}) > 1),
        "approval_status_counts": dict(quality_counts),
        "qualifier_counts": dict(qualifier_counts),
    }


def interval_seconds(times):
    intervals = [(b - a).total_seconds() for a, b in zip(times, times[1:]) if b > a]
    return statistics.median(intervals) if intervals else None


def write_normalized(path: Path, observed, predicted, flags):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp_utc", "observed_ft_mllw", "predicted_ft_mllw", "departure_ft", "source_quality_flag", "source_quality_code", "event_detection_eligible"])
        for timestamp in sorted(observed):
            obs = observed[timestamp]
            pred = predicted.get(timestamp)
            flag = flags.get(timestamp, {})
            eligible = flag.get("q") == "v" and flag.get("f") in {"0,0,0,0", "0,0,0"}
            writer.writerow([stamp(timestamp), f"{obs:.6f}", "" if pred is None else f"{pred:.6f}", "" if pred is None else f"{obs - pred:.6f}", flag.get("f"), flag.get("q"), str(eligible).lower()])


def write_camp(path: Path, camp):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp_utc", "native_gage_height_ft", "source_measurement_label", "approval_status", "qualifier", "parameter_code", "statistic_id", "station_id", "time_series_id"])
        for timestamp in sorted(camp):
            row = camp[timestamp]
            writer.writerow([stamp(timestamp), f"{row['value']:.6f}", CAMP_REFERENCE, row.get("approval_status"), row.get("qualifier"), row.get("parameter_code"), row.get("statistic_id"), row.get("site"), row.get("time_series_id")])


def threshold_episodes(observed, expected=360):
    qualifying = [(timestamp, value) for timestamp, value in sorted(observed.items()) if value >= THRESHOLDS[0]]
    episodes = []
    current = []
    for timestamp, value in qualifying:
        if current and (timestamp - current[-1][0]).total_seconds() > expected * 3:
            episodes.append(current)
            current = []
        current.append((timestamp, value))
    if current:
        episodes.append(current)
    return episodes


def duration_above(rows, threshold, expected):
    total = 0.0
    for index, (timestamp, value) in enumerate(rows):
        if value < threshold:
            continue
        next_time = rows[index + 1][0] if index + 1 < len(rows) else timestamp + dt.timedelta(seconds=expected)
        gap = (next_time - timestamp).total_seconds()
        if gap <= expected * 3:
            total += min(gap, expected)
    return total


def episode_summary(index, rows, predicted, camp, expected):
    start, end = rows[0][0], rows[-1][0]
    peak_time, peak_value = max(rows, key=lambda item: item[1])
    pred = predicted.get(peak_time)
    local = [(timestamp, row) for timestamp, row in camp.items() if start <= timestamp <= end]
    local_peak = max(local, key=lambda item: item[1]["value"]) if local else None
    return {
        "episode_id": f"portland-threshold-episode-{index:03d}",
        "start_utc": stamp(start), "end_utc": stamp(end),
        "portland_peak_utc": stamp(peak_time), "portland_peak_ft_mllw": peak_value,
        "portland_prediction_at_peak_ft_mllw": pred,
        "portland_departure_at_peak_ft": None if pred is None else peak_value - pred,
        "duration_above_12h": duration_above(rows, 12.0, expected) / 3600,
        "duration_above_13h": duration_above(rows, 13.0, expected) / 3600,
        "duration_above_14h": duration_above(rows, 14.0, expected) / 3600,
        "threshold_exceeding_sample_count": len(rows),
        "camp_ellis_peak_utc": None if local_peak is None else stamp(local_peak[0]),
        "camp_ellis_native_peak_ft": None if local_peak is None else local_peak[1]["value"],
        "camp_ellis_measurement_reference": CAMP_REFERENCE,
        "peak_timing_difference_minutes": None if local_peak is None else (local_peak[0] - peak_time).total_seconds() / 60,
        "camp_ellis_sample_count_in_episode": len(local),
        "datum_comparison_allowed": False,
        "quality_policy": "Portland q=v and all source data flags zero; Camp Ellis Approved with no qualifier; all raw values remain separately retained.",
    }


def build_events(observed, predicted, camp, expected):
    episodes = threshold_episodes(observed, expected)
    episode_rows = [episode_summary(index, rows, predicted, camp, expected) for index, rows in enumerate(episodes, start=1)]
    clusters = []
    cluster_episode_ids = []
    for index, episode in enumerate(episodes, start=1):
        if clusters and episode[0][0] - clusters[-1][-1][0] <= dt.timedelta(hours=72):
            clusters[-1].extend(episode)
            cluster_episode_ids[-1].append(index)
        else:
            clusters.append(list(episode))
            cluster_episode_ids.append([index])
    events = []
    for index, (rows, ids) in enumerate(zip(clusters, cluster_episode_ids), start=1):
        start, end = rows[0][0], rows[-1][0]
        peak_time, peak_value = max(rows, key=lambda item: item[1])
        pred = predicted.get(peak_time)
        events.append({
            "event_id": f"portland-threshold-cluster-{index:03d}",
            "start_utc": stamp(start), "end_utc": stamp(end),
            "portland_cluster_peak_utc": stamp(peak_time), "portland_cluster_peak_ft_mllw": peak_value,
            "portland_prediction_at_cluster_peak_ft_mllw": pred,
            "portland_departure_at_cluster_peak_ft": None if pred is None else peak_value - pred,
            "threshold_episode_count": len(ids), "episode_ids": [f"portland-threshold-episode-{item:03d}" for item in ids],
            "cluster_duration_above_12h": sum(episode_rows[item - 1]["duration_above_12h"] for item in ids),
            "cluster_duration_above_13h": sum(episode_rows[item - 1]["duration_above_13h"] for item in ids),
            "cluster_duration_above_14h": sum(episode_rows[item - 1]["duration_above_14h"] for item in ids),
            "peak_timing_difference_minutes": episode_rows[ids[0] - 1]["peak_timing_difference_minutes"] if len(ids) == 1 else None,
            "timing_note": "Peak timing is reported only for a single threshold episode. Cluster-wide maxima span multiple tidal cycles and are not a regional lag estimate." if len(ids) > 1 else "Episode-level paired timing; not a validated predictive lag.",
            "method_note": "A Portland 12-ft threshold cluster is a descriptive grouping of adjacent threshold episodes within 72 hours, not a complete coastal-storm catalog.",
        })
    return events, episode_rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--portland", type=Path, default=Path("phase2-portland-archive"))
    parser.add_argument("--camp-ellis", type=Path, default=Path("phase2-camp-ellis"))
    parser.add_argument("--out", type=Path, default=Path("phase2-analysis"))
    args = parser.parse_args()
    all_portland, qualified_portland, predicted, flags, portland_stats = load_portland(args.portland)
    camp_all, camp_qualified, camp_stats = load_camp_ellis(args.camp_ellis)
    expected = interval_seconds(sorted(qualified_portland)) or 360
    events, episodes = build_events(qualified_portland, predicted, camp_qualified, expected)
    write_normalized(args.out / "portland-water-levels.csv.gz", all_portland, predicted, flags)
    write_camp(args.out / "camp-ellis-native.csv.gz", camp_all)
    annual = defaultdict(lambda: {"clusters": 0, "threshold_episodes": 0, "above_12": 0, "above_13": 0, "above_14": 0, "peak_ft_mllw": None})
    seasonal = Counter()
    for event in events:
        year = event["start_utc"][:4]
        a = annual[year]
        a["clusters"] += 1
        a["threshold_episodes"] += event["threshold_episode_count"]
        a["above_12"] += 1
        a["above_13"] += event["cluster_duration_above_13h"] > 0
        a["above_14"] += event["cluster_duration_above_14h"] > 0
        a["peak_ft_mllw"] = max(a["peak_ft_mllw"] or event["portland_cluster_peak_ft_mllw"], event["portland_cluster_peak_ft_mllw"])
        seasonal[dt.datetime.fromisoformat(event["start_utc"].replace("Z", "+00:00")).strftime("%B")] += 1
    summary = {
        "schema_version": 2, "portland_station": "8418150", "portland_datum": "MLLW",
        "camp_ellis_station": "432742070225401", "camp_ellis_measurement_reference": CAMP_REFERENCE,
        "portland_observation_count": len(all_portland), "portland_raw_observation_count": portland_stats["raw_observation_count"],
        "portland_qualified_observation_count": len(qualified_portland), "portland_prediction_count": len(predicted),
        "portland_matched_prediction_count": sum(timestamp in predicted for timestamp in all_portland),
        "camp_ellis_observation_count": len(camp_all), "camp_ellis_raw_observation_count": camp_stats["raw_observation_count"],
        "camp_ellis_qualified_observation_count": len(camp_qualified),
        "portland_start_utc": min(all_portland).isoformat().replace("+00:00", "Z") if all_portland else None,
        "portland_end_utc": max(all_portland).isoformat().replace("+00:00", "Z") if all_portland else None,
        "camp_ellis_start_utc": min(camp_all).isoformat().replace("+00:00", "Z") if camp_all else None,
        "camp_ellis_end_utc": max(camp_all).isoformat().replace("+00:00", "Z") if camp_all else None,
        "median_portland_interval_seconds": expected,
        "highest_portland_observed_ft_mllw": max(all_portland.values()) if all_portland else None,
        "highest_portland_qualified_ft_mllw": max(qualified_portland.values()) if qualified_portland else None,
        "highest_portland_prediction_ft_mllw": max(predicted.values()) if predicted else None,
        "highest_portland_departure_ft": max((all_portland[t] - predicted[t] for t in all_portland if t in predicted), default=None),
        "highest_camp_ellis_native_ft": max((row["value"] for row in camp_all.values()), default=None),
        "portland_threshold_cluster_count": len(events), "portland_threshold_episode_count": len(episodes),
        "events": events, "episodes": episodes, "annual": dict(sorted(annual.items())),
        "seasonal_cluster_count": dict(sorted(seasonal.items())), "portland_quality": portland_stats,
        "camp_ellis_quality": camp_stats,
        "limitations": [
            "The catalog describes Portland 12-ft MLLW threshold episodes and 72-hour clusters, not all coastal storms or all local Camp Ellis events.",
            "Camp Ellis is retained in the USGS source-native gage-height series. The source label mentions feet above NAVD88, radar, but an authoritative conversion to Portland MLLW has not been established; no conversion is applied.",
            "Episode duration is a left-endpoint six-minute sampled estimate with a nominal final interval; long gaps terminate an episode and are not filled.",
            "Cluster counts depend on the transparent 72-hour grouping rule and should not be interpreted as long-term climate trends.",
            "Portland event detection uses verified observations with zero data flags. Preliminary and flagged records remain in the normalized archive but are excluded from the qualified event detector.",
            "Duplicate timestamps are counted and not silently used to define an event; raw overlapping chunks remain available for audit.",
        ],
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "historical-event-catalog.json").write_text(json.dumps(summary, indent=2) + "\n")
    with (args.out / "historical-event-catalog.csv").open("w", newline="", encoding="utf-8") as handle:
        rows = episodes
        if rows:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps({"portland_unique_observations": len(all_portland), "portland_qualified_observations": len(qualified_portland), "camp_ellis_unique_observations": len(camp_all), "camp_ellis_raw_observations": camp_stats["raw_observation_count"], "clusters": len(events), "episodes": len(episodes), "expected_interval_seconds": expected}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
