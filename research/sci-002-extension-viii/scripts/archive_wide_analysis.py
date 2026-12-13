#!/usr/bin/env python3
"""Produce a compact archive-wide Portland event catalogue and QC summary.

Inputs are the existing qualified DATA-003 derivatives. No source acquisition
or datum conversion occurs here. Camp Ellis values remain source-native and are
not used to classify Portland thresholds.
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import statistics
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_time(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def percentile(values, fraction):
    ordered = sorted(values)
    if not ordered:
        return None
    position = fraction * (len(ordered) - 1)
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return round(float(ordered[lower]), 6)
    weight = position - lower
    return round(float(ordered[lower] * (1 - weight) + ordered[upper] * weight), 6)


def load_portland(path: Path):
    rows = []
    quality = collections.Counter()
    flags = collections.Counter()
    with gzip.open(path, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            timestamp = parse_time(row["timestamp_utc"])
            observed = float(row["observed_ft_mllw"])
            predicted = float(row["predicted_ft_mllw"])
            eligible = row["event_detection_eligible"].lower() == "true"
            rows.append({
                "timestamp": timestamp,
                "observed": observed,
                "predicted": predicted,
                "departure": float(row["departure_ft"]),
                "quality_flag": row["source_quality_flag"],
                "quality_code": row["source_quality_code"],
                "eligible": eligible,
            })
            quality[row["source_quality_flag"]] += 1
            flags[row["source_quality_code"]] += 1
    return rows, quality, flags


def annual_coverage(rows):
    grouped = collections.defaultdict(list)
    for row in rows:
        grouped[row["timestamp"].year].append(row)
    output = {}
    for year, values in sorted(grouped.items()):
        values.sort(key=lambda row: row["timestamp"])
        expected = int((values[-1]["timestamp"] - values[0]["timestamp"]).total_seconds() / 360) + 1
        qualified = sum(row["eligible"] for row in values)
        output[str(year)] = {
            "raw_rows": len(values),
            "qualified_rows": qualified,
            "first_timestamp_utc": values[0]["timestamp"].isoformat().replace("+00:00", "Z"),
            "last_timestamp_utc": values[-1]["timestamp"].isoformat().replace("+00:00", "Z"),
            "span_expected_6min_samples": expected,
            "qualified_span_coverage_fraction": round(qualified / expected, 6) if expected else None,
            "note": "span denominator uses first and last available timestamp in this archive year; it is not a full-calendar completeness claim",
        }
    return output


def episode_summary(episodes):
    peaks = [float(event["portland_peak_ft_mllw"]) for event in episodes]
    departures = [float(event["portland_departure_at_peak_ft"]) for event in episodes]
    durations = [float(event["duration_above_12h"]) for event in episodes]
    return {
        "episode_count": len(episodes),
        "peak_ft_mllw": {"min": min(peaks), "median": statistics.median(peaks), "p90": percentile(peaks, 0.9), "max": max(peaks)},
        "departure_at_peak_ft": {"min": min(departures), "median": statistics.median(departures), "p90": percentile(departures, 0.9), "max": max(departures)},
        "duration_above_12h": {"min": min(durations), "median": statistics.median(durations), "p90": percentile(durations, 0.9), "max": max(durations)},
        "episodes_above_13ft": sum(value >= 13 for value in peaks),
        "episodes_above_14ft": sum(value >= 14 for value in peaks),
        "longest_episode_id": max(episodes, key=lambda event: float(event["duration_above_12h"]))["episode_id"],
        "maximum_peak_episode_id": max(episodes, key=lambda event: float(event["portland_peak_ft_mllw"]))["episode_id"],
        "maximum_departure_episode_id": max(episodes, key=lambda event: float(event["portland_departure_at_peak_ft"]))["episode_id"],
    }


def partition(episodes, start_year, end_year):
    selected = [event for event in episodes if start_year <= int(event["start_utc"][:4]) <= end_year]
    return {
        "start_year": start_year,
        "end_year": end_year,
        "episode_count": len(selected),
        "max_peak_ft_mllw": max((float(event["portland_peak_ft_mllw"]) for event in selected), default=None),
        "max_departure_at_peak_ft": max((float(event["portland_departure_at_peak_ft"]) for event in selected), default=None),
        "use": "descriptive time partition reserved for future calibration/validation separation; no model was fit",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--portland-csv", type=Path, required=True)
    parser.add_argument("--catalog-json", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-csv", type=Path, required=True)
    args = parser.parse_args()

    rows, quality, flags = load_portland(args.portland_csv)
    catalog = json.loads(args.catalog_json.read_text())
    episodes = catalog["episodes"]
    clusters = catalog["events"]

    # Verify the compact catalog against the actual normalized source row span.
    qualified_rows = [row for row in rows if row["eligible"]]
    output = {
        "assignment": "SCI-002 Extension VIII",
        "workstream": "archive-wide historical coastal climatology and event catalogue",
        "maturity": "research-only descriptive archive validation",
        "method": {
            "thresholds_ft_mllw": {"minor": 12, "moderate": 13, "major": 14},
            "station": "NOAA CO-OPS 8418150 Portland",
            "datum": "MLLW",
            "time_basis": "UTC machine timestamps; display conversion is outside this research product",
            "duration": "qualified catalog left-endpoint six-minute sampled estimate; long gaps terminate episodes; no interpolated crossing",
            "departure": "observed minus same-timestamp astronomical prediction at Portland only",
            "event_vs_residual": "peak water level and departure at the peak are separate fields; maximum departure is not treated as maximum water level",
        },
        "source": {
            "normalized_portland_file": args.portland_csv.name,
            "normalized_portland_file_bytes": args.portland_csv.stat().st_size,
            "normalized_portland_file_sha256": sha256(args.portland_csv),
            "recovered_catalog_file": args.catalog_json.name,
            "recovered_catalog_file_bytes": args.catalog_json.stat().st_size,
            "recovered_catalog_file_sha256": sha256(args.catalog_json),
            "private_source_rights": "raw archive and source-specific records remain private; this is a compact derived product",
        },
        "archive_coverage": {
            "raw_observation_rows": len(rows),
            "qualified_observation_rows": len(qualified_rows),
            "qualified_fraction_of_raw": round(len(qualified_rows) / len(rows), 6),
            "prediction_rows": catalog["portland_prediction_count"],
            "matched_prediction_rows": catalog["portland_matched_prediction_count"],
            "start_utc": catalog["portland_start_utc"],
            "end_utc": catalog["portland_end_utc"],
            "median_interval_seconds": catalog["median_portland_interval_seconds"],
            "quality_counts": dict(quality),
            "source_quality_code_counts": dict(flags),
            "annual_span_coverage": annual_coverage(rows),
        },
        "catalog_reconciliation": {
            "catalog_episode_count": len(episodes),
            "catalog_cluster_count": len(clusters),
            "registered_episode_count": 98,
            "registered_cluster_count": 54,
            "episode_count_matches_registered": len(episodes) == 98,
            "cluster_count_matches_registered": len(clusters) == 54,
            "qualified_archive_sha256_from_prior_reproduction": "167a52ba4c0fd9881a23ddf3867c999e6a65833d11b820808991e05d1da720c1",
            "reproduction_note": "The recovered catalog is retained as the qualified episode definition; the new analysis expands distribution, partition and completeness diagnostics without substituting a different detector.",
        },
        "episode_distribution": episode_summary(episodes),
        "annual_catalog": catalog["annual"],
        "seasonal_cluster_count": catalog["seasonal_cluster_count"],
        "time_partitions": {
            "development_2016_2023": partition(episodes, 2016, 2023),
            "holdout_2024_2026": partition(episodes, 2024, 2026),
        },
        "ranked_episodes": {
            "top_by_peak_ft_mllw": sorted(episodes, key=lambda event: float(event["portland_peak_ft_mllw"]), reverse=True)[:10],
            "top_by_departure_at_peak_ft": sorted(episodes, key=lambda event: float(event["portland_departure_at_peak_ft"]), reverse=True)[:10],
        },
        "camp_ellis_boundary": {
            "raw_rows": catalog["camp_ellis_raw_observation_count"],
            "unique_timestamps": catalog["camp_ellis_observation_count"],
            "qualified_rows": catalog["camp_ellis_qualified_observation_count"],
            "native_reference": catalog["camp_ellis_measurement_reference"],
            "absolute_comparison_to_portland_mllw": False,
        },
        "limitations": [
            "This is a descriptive archive-period catalogue, not a return-period, frequency, trend or probability estimate.",
            "The 2016-2023 and 2024-2026 partitions are leakage-control scaffolding for future work, not a validated model or independent scientific validation result.",
            "Camp Ellis remains native NAVD88 source gage height and is not used for Portland threshold classification.",
            "The catalog does not establish spatial flooding, road closure, impact, causality, or forecast skill.",
        ],
    }
    args.output_json.write_text(json.dumps(output, indent=2) + "\n")
    fields = ["episode_id", "start_utc", "end_utc", "portland_peak_utc", "portland_peak_ft_mllw", "portland_prediction_at_peak_ft_mllw", "portland_departure_at_peak_ft", "duration_above_12h", "duration_above_13h", "duration_above_14h", "threshold_exceeding_sample_count", "camp_ellis_peak_utc", "camp_ellis_native_peak_ft", "peak_timing_difference_minutes", "datum_comparison_allowed"]
    with args.output_csv.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for event in episodes:
            writer.writerow({field: event.get(field) for field in fields})


if __name__ == "__main__":
    main()
