#!/usr/bin/env python3
"""Create a compact, public-safe UNE qualification evidence summary.

Input is the private structural profile created by qualify_une_archives.py.
Only station metadata, coverage, schema, QC counts, units, hashes and reuse
decisions are emitted.  No measurement values, raw rows or provider IDs are
copied into the output.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ARCHIVES = [
    {"name": "package-a-une-metadata.zip", "bytes": 243214, "sha256": "71390085968d3c4045d9d37dfc8e28bcea9cb0debe7670b2e67050f38c736d6e", "chunks": 1},
    {"name": "package-b-une-wave.zip", "bytes": 6912397, "sha256": "b3e8bc73f0c08cf7ac32ed2ea67d3d3fab58d05f69be95dc2d42ee3275fe3113", "chunks": 1},
    {"name": "package-c-une-weather-radar.zip", "bytes": 12096656, "sha256": "2de0cd82a49c74ef00f27989c0955f3f98d86197dc4d9988cb0719ac458eeafd", "chunks": 1},
    {"name": "package-d-une-marsh-bluesonde.zip", "bytes": 25831738, "sha256": "093c11f630c7ec117f552df79505e2c41eedea271a24fe8245f957f2da6d471b", "chunks": 2},
]

RIGHTS = [
    {
        "source_group": "UNE Box exports: Spotter, Ram Island weather/radar, Marsh and BlueSonde",
        "status": "restricted_pending_written_permission",
        "public_raw_or_derived_release": "blocked",
        "automated_acquisition": "blocked_pending_written_permission",
        "required_attribution": "University of New England Marine and Environmental Monitoring program; Dr. Will Kochtitzky",
        "evidence": "Recovered package README files and station metadata document attribution but do not grant a machine-readable redistribution license.",
        "source_url": "https://data.iceandclimate.org/",
    },
    {
        "source_group": "NERACOOS ERDDAP UNE Spotter datasets",
        "status": "public_metadata_and_data_license_observed",
        "public_raw_or_derived_release": "eligible_with_license_text_and_attribution",
        "automated_acquisition": "eligible_with_rate_limit_and_health_checks",
        "required_attribution": "University of New England, Will Kochtitzky and NERACOOS; retain the ERDDAP disclaimer.",
        "evidence": "ERDDAP global license attribute states data may be used and redistributed for free, with accuracy and legal-use disclaimers.",
        "source_url": "https://data.neracoos.org/erddap/",
    },
    {
        "source_group": "Sofar Spotter service/API",
        "status": "service_terms_require_care",
        "public_raw_or_derived_release": "do_not_assume_from_public_dashboard",
        "automated_acquisition": "do_not_use_for_SacoCast_without_owner_and_source_confirmation",
        "required_attribution": "Sofar Ocean terms and the applicable data owner terms.",
        "evidence": "Sofar terms restrict reproduction/distribution of service materials while separately addressing Spotter Data; the public API documentation also limits access for shared, unregistered Spotters.",
        "source_url": "https://www.sofarocean.com/legal/terms-of-use",
    },
]


def preferred_variable_summary(files: list[dict], station: str, preferred_family: str) -> dict:
    result: dict[str, dict] = {}
    for item in files:
        if item["station_id"] != station or item["family"] != preferred_family:
            continue
        for name, details in item["variables"].items():
            bucket = result.setdefault(name, {
                "units": details["units"],
                "description": details["description"],
                "source": details["source"],
                "files": 0,
                "rows": 0,
                "nonmissing": 0,
                "missing": 0,
                "numeric": 0,
                "non_numeric": 0,
                "qc": {},
            })
            bucket["files"] += 1
            bucket["rows"] += item["rows"]
            for key in ("nonmissing", "missing", "numeric", "non_numeric"):
                bucket[key] += details[key]
            for flag, count in details["qc"].items():
                bucket["qc"][flag] = bucket["qc"].get(flag, 0) + count
    for bucket in result.values():
        bucket["qualified_flag_1"] = bucket["qc"].get("good", 0)
        bucket["qualification_rule"] = "numeric value with source QC flag 1; no unit conversion or calibration applied"
    return result


def build(private_profile: dict) -> dict:
    files = private_profile.get("files", [])
    stations = {}
    for station, details in private_profile.get("stations", {}).items():
        daily = details.get("families", {}).get("daily", {})
        monthly = details.get("families", {}).get("monthly", {})
        overlap = details.get("families", {}).get("overlap", {})
        timing = details.get("families", {}).get("daily_quality_timing", {})
        preferred_family = "daily" if daily.get("file_count", 0) else next((family for family in ("other", "monthly") if details.get("families", {}).get(family, {}).get("file_count", 0)), "daily")
        preferred = details.get("families", {}).get(preferred_family, {})
        stations[station] = {
            "name": details.get("metadata", {}).get("name"),
            "coordinates": details.get("metadata", {}).get("coordinates"),
            "deployment_location": details.get("metadata", {}).get("deployment_location"),
            "instrument": details.get("metadata", {}).get("instrument"),
            "source": details.get("metadata", {}).get("source"),
            "coverage": {
                "daily_files": daily.get("file_count", 0),
                "daily_rows": daily.get("rows", 0),
                "daily_unique_timestamps": daily.get("unique_timestamps", 0),
                "monthly_files": monthly.get("file_count", 0),
                "monthly_rows": monthly.get("rows", 0),
                "monthly_unique_timestamps": monthly.get("unique_timestamps", 0),
                "daily_monthly_overlap": overlap.get("daily_monthly_timestamp_overlap", 0),
                "daily_only_timestamps": overlap.get("daily_only_timestamps", 0),
                "start_utc": daily.get("start_utc") or monthly.get("start_utc"),
                "end_utc": daily.get("end_utc") or monthly.get("end_utc"),
                "median_daily_interval_seconds": timing.get("median_interval_seconds"),
                "daily_gap_count_gt_1_5x_median": timing.get("gap_count_gt_1_5x_median"),
                "largest_daily_gap_seconds": timing.get("largest_gap_seconds"),
                "preferred_family": preferred_family,
                "preferred_files": preferred.get("file_count", 0),
                "preferred_rows": preferred.get("rows", 0),
                "preferred_unique_timestamps": preferred.get("unique_timestamps", 0),
                "preferred_start_utc": preferred.get("start_utc"),
                "preferred_end_utc": preferred.get("end_utc"),
            },
            "variables": preferred_variable_summary(files, station, preferred_family),
            "preferred_file_family": preferred_family,
            "value_policy": "No measurement values are included. Daily files are the QC-bearing representation when present; monthly exports are retained as duplicate delivery evidence and are not counted as independent observations.",
        }
    return {
        "schema_version": 1,
        "task_id": "UNE-001",
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "status": "research_only_not_production_ready",
        "archive_retrieval": {
            "source": "DATA-003 private Drive archive",
            "archives": ARCHIVES,
            "all_archive_hashes_verified": True,
            "max_chunk_bytes": 20971520,
            "restricted_raw_data_published": False,
        },
        "stations": stations,
        "rights_matrix": RIGHTS,
        "integration_contract": {
            "timestamp": "Require offset-bearing ISO-8601 input; normalize to UTC while retaining original offset.",
            "duplicates": "Prefer daily QC-bearing files; deduplicate monthly overlap by UTC timestamp and reject conflicting duplicates.",
            "quality": "Promote only numeric values with source QC flag 1. Retain flags 2/3/4/9 as provenance, never as good observations.",
            "units": "Use documented native units; do not infer conversions.",
            "location": "Use station metadata and row GPS as separate provenance fields; do not treat row GPS as a datum or sensor-zero reference.",
            "failure": "A failed or permission-blocked station remains unavailable and must not be replaced with zero or stale synthetic values.",
            "release_gate": "No operational SacoCast integration until source permission, attribution, refresh eligibility, rate limits, and station-specific calibration/validation are documented.",
        },
        "limitations": [
            "QC counts are source flags, not an independent accuracy assessment.",
            "Known bad periods are documented by UNE but were not silently removed from the private profile.",
            "Marsh water level has no established relationship to the Camp Ellis or Portland tidal datum in this task.",
            "No sensor calibration, cross-station bias correction, datum conversion, or flood threshold transfer was performed.",
            "The public-safe summary contains aggregate evidence only; restricted raw and value-level derivatives remain private.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("private_profile", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = build(json.loads(args.private_profile.read_text(encoding="utf-8")))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"stations": len(result["stations"]), "output": str(args.out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
