#!/usr/bin/env python3
"""Independent, deterministic Portland threshold episode reconstruction.

The detector is intentionally stdlib-only.  It does not infer storms or return
periods.  It describes qualified NOAA observations at the Portland station in
ft MLLW and preserves the prior catalog's native-unit and descriptive scope.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import pathlib
from collections import Counter
from typing import Iterable

UTC = dt.timezone.utc
SAMPLE_SECONDS = 6 * 60
EPISODE_GAP_SECONDS = 18 * 60
CLUSTER_GAP_SECONDS = 72 * 60 * 60
THRESHOLDS = (12.0, 13.0, 14.0)


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def parse_time(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def finite_float(value: str) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def quality_rank(row: dict[str, str]) -> int:
    if row.get("source_quality_code") == "v" and row.get("source_quality_flag") == "0,0,0,0":
        return 3
    if row.get("source_quality_code") == "v":
        return 2
    if row.get("source_quality_code") == "p":
        return 1
    return 0


def load_rows(path: pathlib.Path) -> dict:
    """Load, validate, deterministically deduplicate, and qualify observations."""
    raw_rows: list[dict] = []
    malformed = 0
    with gzip.open(path, "rt", newline="") as stream:
        for source_index, row in enumerate(csv.DictReader(stream)):
            try:
                timestamp = parse_time(row["timestamp_utc"])
                observed = finite_float(row["observed_ft_mllw"])
                if observed is None:
                    raise ValueError("non-finite observation")
                row = dict(row)
                row["_timestamp"] = timestamp
                row["_observed"] = observed
                row["_source_index"] = source_index
                raw_rows.append(row)
            except (KeyError, ValueError, OverflowError):
                malformed += 1

    groups: dict[dt.datetime, list[dict]] = {}
    for row in raw_rows:
        groups.setdefault(row["_timestamp"], []).append(row)
    duplicate_groups = {key: values for key, values in groups.items() if len(values) > 1}

    # Highest known NOAA quality wins; source order breaks exact ties.
    selected = [max(values, key=lambda row: (quality_rank(row), -row["_source_index"]))
                for values in groups.values()]
    selected.sort(key=lambda row: row["_timestamp"])
    qualified = [row for row in selected
                 if row.get("source_quality_code") == "v"
                 and row.get("source_quality_flag") == "0,0,0,0"
                 and row.get("event_detection_eligible", "").lower() == "true"]

    def gap_stats(sequence: list[dict]) -> dict:
        gaps = [int((b["_timestamp"] - a["_timestamp"]).total_seconds())
                for a, b in zip(sequence, sequence[1:])]
        return {
            "interval_count": len(gaps),
            "six_minute_intervals": sum(gap == SAMPLE_SECONDS for gap in gaps),
            "non_six_minute_intervals": sum(gap != SAMPLE_SECONDS for gap in gaps),
            "gaps_over_six_minutes": sum(gap > SAMPLE_SECONDS for gap in gaps),
            "negative_or_zero_intervals": sum(gap <= 0 for gap in gaps),
            "maximum_gap_seconds": max(gaps, default=0),
            "gap_seconds_distribution": dict(sorted(Counter(gaps).items())),
        }

    return {
        "raw_rows": raw_rows,
        "selected_rows": selected,
        "qualified_rows": qualified,
        "malformed_rows": malformed,
        "duplicate_group_count": len(duplicate_groups),
        "duplicate_extra_rows": sum(len(values) - 1 for values in duplicate_groups.values()),
        "raw_gap_stats": gap_stats(selected),
        "qualified_gap_stats": gap_stats(qualified),
        "quality_combinations": dict(sorted(Counter(
            (row.get("source_quality_code", ""), row.get("source_quality_flag", ""),
             row.get("event_detection_eligible", "")).__str__()
            for row in raw_rows).items())),
    }


def group_threshold_rows(rows: list[dict], threshold: float, gap_seconds: int) -> list[list[dict]]:
    hits = [row for row in rows if row["_observed"] >= threshold]
    episodes: list[list[dict]] = []
    current: list[dict] = []
    for row in hits:
        if current and (row["_timestamp"] - current[-1]["_timestamp"]).total_seconds() > gap_seconds:
            episodes.append(current)
            current = []
        current.append(row)
    if current:
        episodes.append(current)
    return episodes


def duration_hours(rows: list[dict], endpoint_interval_seconds: int = SAMPLE_SECONDS) -> float:
    if not rows:
        return 0.0
    # Each qualified threshold observation contributes one nominal six-minute
    # observation interval.  No interpolation is performed across gaps.
    return round(len(rows) * endpoint_interval_seconds / 3600.0, 6)


def elapsed_span_hours(rows: list[dict]) -> float:
    if not rows:
        return 0.0
    return round((rows[-1]["_timestamp"] - rows[0]["_timestamp"]).total_seconds() / 3600.0, 6)


def make_episode(rows: list[dict], number: int, duration_interval_seconds: int = SAMPLE_SECONDS) -> dict:
    peak = max(rows, key=lambda row: (row["_observed"], -row["_source_index"]))
    result = {
        "episode_id": f"fresh-portland-threshold-episode-{number:03d}",
        "start_utc": iso(rows[0]["_timestamp"]),
        "end_utc": iso(rows[-1]["_timestamp"]),
        "portland_peak_utc": iso(peak["_timestamp"]),
        "portland_peak_ft_mllw": round(peak["_observed"], 6),
        "portland_prediction_at_peak_ft_mllw": finite_float(peak.get("predicted_ft_mllw")),
        "portland_departure_at_peak_ft": finite_float(peak.get("departure_ft")),
        "threshold_exceeding_sample_count": len(rows),
        "duration_above_12h": duration_hours(rows, duration_interval_seconds),
        "duration_above_13h": duration_hours([r for r in rows if r["_observed"] >= 13], duration_interval_seconds),
        "duration_above_14h": duration_hours([r for r in rows if r["_observed"] >= 14], duration_interval_seconds),
        "max_inter_hit_gap_minutes": round(max(
            [(b["_timestamp"] - a["_timestamp"]).total_seconds() / 60 for a, b in zip(rows, rows[1:])],
            default=0.0), 6),
    }
    return result


def make_clusters(episodes: list[dict], gap_seconds: int = CLUSTER_GAP_SECONDS) -> list[dict]:
    clusters: list[list[dict]] = []
    current: list[dict] = []
    for episode in episodes:
        start = parse_time(episode["start_utc"])
        if current and (start - parse_time(current[-1]["end_utc"])).total_seconds() > gap_seconds:
            clusters.append(current)
            current = []
        current.append(episode)
    if current:
        clusters.append(current)

    result = []
    for number, cluster in enumerate(clusters, 1):
        peak = max(cluster, key=lambda item: (item["portland_peak_ft_mllw"], item["portland_peak_utc"]))
        result.append({
            "cluster_id": f"fresh-portland-threshold-cluster-{number:03d}",
            "start_utc": cluster[0]["start_utc"],
            "end_utc": cluster[-1]["end_utc"],
            "portland_cluster_peak_utc": peak["portland_peak_utc"],
            "portland_cluster_peak_ft_mllw": peak["portland_peak_ft_mllw"],
            "threshold_episode_count": len(cluster),
            "episode_ids": [item["episode_id"] for item in cluster],
            "cluster_duration_above_12h": round(sum(item["duration_above_12h"] for item in cluster), 6),
        })
    return result


def identity_comparison(fresh: list[dict], prior: list[dict], id_key: str) -> list[dict]:
    output = []
    for index in range(max(len(fresh), len(prior))):
        f = fresh[index] if index < len(fresh) else None
        p = prior[index] if index < len(prior) else None
        fields = (("start_utc", "end_utc", "portland_peak_utc", "portland_peak_ft_mllw",
                   "threshold_exceeding_sample_count") if id_key == "episode" else
                  ("start_utc", "end_utc", "portland_cluster_peak_utc",
                   "portland_cluster_peak_ft_mllw", "threshold_episode_count"))
        duration_fields = (("duration_above_12h", "duration_above_13h", "duration_above_14h")
                           if id_key == "episode" else ("cluster_duration_above_12h",))
        equal = bool(f and p and all(f.get(field) == p.get(field) for field in fields))
        duration_match = bool(f and p and all(
            abs(float(f.get(field)) - float(p.get(field))) <= 1e-9 for field in duration_fields))
        prior_id_key = "event_id" if id_key == "cluster" else f"{id_key}_id"
        item = {"ordinal": index + 1, "fresh_id": f.get(f"{id_key}_id") if f else None, "prior_id": p.get(prior_id_key) if p else None, "exact_identity_match": equal, "duration_match_within_1e-9h": duration_match}
        for field in fields + duration_fields:
            item[f"fresh_{field}"] = f.get(field) if f else None
            item[f"prior_{field}"] = p.get(field) if p else None
        output.append(item)
    return output


def analyze(input_path: pathlib.Path, prior_path: pathlib.Path, output_dir: pathlib.Path) -> dict:
    loaded = load_rows(input_path)
    prior = json.loads(prior_path.read_text())
    episodes_rows = group_threshold_rows(loaded["qualified_rows"], 12.0, EPISODE_GAP_SECONDS)
    episodes = [make_episode(rows, i + 1) for i, rows in enumerate(episodes_rows)]
    clusters = make_clusters(episodes)
    episode_identity = identity_comparison(episodes, prior["episodes"], "episode")
    cluster_identity = identity_comparison(clusters, prior["events"], "cluster")

    gap_sensitivity = []
    for gap_minutes in (6, 12, 18, 24, 30, 60):
        candidate_eps = [make_episode(rows, i + 1) for i, rows in enumerate(
            group_threshold_rows(loaded["qualified_rows"], 12.0, gap_minutes * 60))]
        candidate_clusters = make_clusters(candidate_eps)
        base_ids = {(e["start_utc"], e["end_utc"]) for e in episodes}
        ids = {(e["start_utc"], e["end_utc"]) for e in candidate_eps}
        gap_sensitivity.append({
            "episode_gap_minutes": gap_minutes,
            "episode_count": len(candidate_eps),
            "cluster_count": len(candidate_clusters),
            "exact_base_episode_boundary_count": len(base_ids & ids),
            "new_or_shifted_episode_boundary_count": len(ids - base_ids),
            "episodes_at_or_above_13ft": sum(e["portland_peak_ft_mllw"] >= 13 for e in candidate_eps),
            "episodes_at_or_above_14ft": sum(e["portland_peak_ft_mllw"] >= 14 for e in candidate_eps),
        })

    duration_sensitivity = []
    for episode_rows, episode in zip(episodes_rows, episodes):
        duration_sensitivity.append({
            "episode_id": episode["episode_id"],
            "start_utc": episode["start_utc"],
            "end_utc": episode["end_utc"],
            "nominal_6min_duration_above_12h": episode["duration_above_12h"],
            "elapsed_first_to_last_span_above_12h": elapsed_span_hours(episode_rows),
            "nominal_minus_elapsed_span_hours": round(episode["duration_above_12h"] - elapsed_span_hours(episode_rows), 6),
            "max_inter_hit_gap_minutes": episode["max_inter_hit_gap_minutes"],
        })

    output_dir.mkdir(parents=True, exist_ok=True)

    def write_json(name: str, value: object) -> pathlib.Path:
        path = output_dir / name
        path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
        return path

    def write_csv(name: str, rows: list[dict]) -> pathlib.Path:
        path = output_dir / name
        fields = sorted({key for row in rows for key in row})
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return path

    write_json("fresh-episodes.json", episodes)
    write_json("fresh-clusters.json", clusters)
    write_json("episode-identity-comparison.json", episode_identity)
    write_json("cluster-identity-comparison.json", cluster_identity)
    write_json("gap-sensitivity.json", gap_sensitivity)
    write_json("duration-sensitivity.json", duration_sensitivity)
    write_csv("fresh-episodes.csv", episodes)
    write_csv("fresh-clusters.csv", clusters)
    write_csv("episode-identity-comparison.csv", episode_identity)
    write_csv("cluster-identity-comparison.csv", cluster_identity)
    write_csv("gap-sensitivity.csv", gap_sensitivity)
    write_csv("duration-sensitivity.csv", duration_sensitivity)

    summary = {
        "method": {
            "station": "NOAA 8418150 Portland",
            "datum": "MLLW",
            "qc": "source_quality_code=v, source_quality_flag exactly 0,0,0,0, event_detection_eligible=true, finite observed value",
            "duplicate_rule": "group by UTC timestamp; retain highest quality rank, then earliest source row; report duplicate groups and discarded extras",
            "six_minute_rule": "raw timestamp grid is audited against 360 seconds; threshold hits are grouped when adjacent hit timestamps are no more than 18 minutes apart, allowing at most two intervening six-minute slots",
            "threshold_rule": "observed_ft_mllw >= 12.0; 13.0 and 14.0 are episode peak/duration subthresholds",
            "duration_rule": "each qualified threshold sample contributes one nominal six-minute observation interval; no interpolation is performed across gaps; elapsed first-to-last span is reported as sensitivity",
            "cluster_rule": "successive episodes belong to one descriptive 72-hour cluster when next start minus prior end is no more than 72 hours",
            "scope": "descriptive qualified station observations; no storm completeness, trend, or return-period inference",
        },
        "input": {
            "path": str(input_path),
            "bytes": input_path.stat().st_size,
            "sha256": sha256(input_path),
            "prior_catalog_path": str(prior_path),
            "prior_catalog_bytes": prior_path.stat().st_size,
            "prior_catalog_sha256": sha256(prior_path),
        },
        "qualification": {
            "raw_rows_read": len(loaded["raw_rows"]),
            "malformed_rows": loaded["malformed_rows"],
            "unique_timestamps_after_deduplication": len(loaded["selected_rows"]),
            "duplicate_timestamp_groups": loaded["duplicate_group_count"],
            "duplicate_extra_rows": loaded["duplicate_extra_rows"],
            "qualified_rows": len(loaded["qualified_rows"]),
            "excluded_after_deduplication": len(loaded["selected_rows"]) - len(loaded["qualified_rows"]),
            "raw_gap_stats": loaded["raw_gap_stats"],
            "qualified_gap_stats": loaded["qualified_gap_stats"],
            "quality_combinations": loaded["quality_combinations"],
        },
        "fresh_detector": {
            "episode_count": len(episodes),
            "cluster_count": len(clusters),
            "episodes_at_or_above_13ft": sum(e["portland_peak_ft_mllw"] >= 13 for e in episodes),
            "episodes_at_or_above_14ft": sum(e["portland_peak_ft_mllw"] >= 14 for e in episodes),
            "highest_peak_ft_mllw": max((e["portland_peak_ft_mllw"] for e in episodes), default=None),
            "longest_nominal_duration_above_12h": max((e["duration_above_12h"] for e in episodes), default=None),
            "max_inter_hit_gap_minutes": max((e["max_inter_hit_gap_minutes"] for e in episodes), default=None),
        },
        "prior_catalog": {
            "episode_count": len(prior["episodes"]),
            "cluster_count": len(prior["events"]),
        },
        "identity": {
            "episode_exact_identity_matches": sum(row["exact_identity_match"] for row in episode_identity),
            "episode_identity_comparisons": len(episode_identity),
            "episode_boundary_discrepancies": sum(not row["exact_identity_match"] for row in episode_identity),
            "episode_duration_discrepancies": sum(not row["duration_match_within_1e-9h"] for row in episode_identity),
            "cluster_exact_identity_matches": sum(row["exact_identity_match"] for row in cluster_identity),
            "cluster_identity_comparisons": len(cluster_identity),
            "cluster_boundary_discrepancies": sum(not row["exact_identity_match"] for row in cluster_identity),
            "cluster_duration_discrepancies": sum(not row["duration_match_within_1e-9h"] for row in cluster_identity),
        },
        "sensitivity": {
            "gap_scenarios": gap_sensitivity,
            "duration_episode_count": len(duration_sensitivity),
            "duration_nominal_minus_span_hours_min": min((r["nominal_minus_elapsed_span_hours"] for r in duration_sensitivity), default=None),
            "duration_nominal_minus_span_hours_max": max((r["nominal_minus_elapsed_span_hours"] for r in duration_sensitivity), default=None),
        },
    }
    summary_path = write_json("s1-results.json", summary)
    manifest = {path.name: {"bytes": path.stat().st_size, "sha256": sha256(path)} for path in sorted(output_dir.iterdir()) if path.is_file() and path.name != "s1-manifest.json"}
    write_json("s1-manifest.json", manifest)
    return summary | {"output_dir": str(output_dir), "summary_path": str(summary_path), "manifest": manifest}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=pathlib.Path, required=True)
    parser.add_argument("--prior", type=pathlib.Path, required=True)
    parser.add_argument("--output-dir", type=pathlib.Path, required=True)
    args = parser.parse_args()
    result = analyze(args.input, args.prior, args.output_dir)
    print(json.dumps({"summary_path": result["summary_path"], "manifest": result["manifest"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
