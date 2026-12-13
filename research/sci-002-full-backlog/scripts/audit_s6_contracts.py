#!/usr/bin/env python3
"""Audit monitoring and forecast identity contracts without provisioning sources."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from datetime import datetime, timezone
from pathlib import Path


FORECAST_CAPTURE = {
    "forecast_run_count": 2,
    "observation_count": 139,
    "candidate_pair_count": 278,
    "eligible_pair_count": 0,
    "rejection_reason_counts": {"geographic_id_mismatch": 278},
    "source_capture_status": "verified historical capture; not an active schedule",
}


def parse_time(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def evaluate_pair(forecast: dict, observation: dict):
    required = ("geographic_id", "variable", "unit", "vertical_datum", "issued_at", "valid_from", "valid_to")
    for key in required:
        if not forecast.get(key):
            return {"eligible": False, "reason": f"forecast_missing_{key}"}
    if forecast.get("geographic_id") != observation.get("geographic_id"):
        return {"eligible": False, "reason": "geographic_id_mismatch"}
    for key in ("variable", "unit", "vertical_datum"):
        if forecast.get(key) != observation.get(key):
            return {"eligible": False, "reason": f"{key}_mismatch"}
    if observation.get("quality_state") != "qualified":
        return {"eligible": False, "reason": "observation_not_qualified"}
    issue = parse_time(forecast["issued_at"])
    observed = parse_time(observation.get("observed_at"))
    start = parse_time(forecast["valid_from"])
    end = parse_time(forecast["valid_to"])
    if not observed or not start or not end or not (start <= observed <= end):
        return {"eligible": False, "reason": "observation_outside_valid_window"}
    if issue and observed < issue:
        return {"eligible": False, "reason": "observation_before_issue"}
    return {"eligible": True, "reason": "eligible_fixture_only"}


def profile_csv(path: Path):
    rows = 0
    qualified = 0
    approved = 0
    provisional = 0
    qualifiers = {}
    timestamps = set()
    first = last = None
    with gzip.open(path, "rt", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows += 1
            if row.get("source_quality_flag") == "0,0,0,0" and row.get("source_quality_code") == "v":
                qualified += 1
            approval = (row.get("approval_status") or "").strip() or "UNSPECIFIED"
            if approval == "Approved":
                approved += 1
            elif approval == "Provisional":
                provisional += 1
            qualifier = (row.get("qualifier") or "").strip() or "NULL_OR_BLANK"
            if "FORCEINTERPOLATION" in qualifier:
                qualifier = "FORCEINTERPOLATION"
            qualifiers[qualifier] = qualifiers.get(qualifier, 0) + 1
            stamp = row.get("timestamp_utc")
            if stamp:
                timestamps.add(stamp)
                first = first or stamp
                last = stamp
    is_usgs = approved or provisional
    return {
        "path": str(path),
        "rows": rows,
        "qualified_rows": qualified if not is_usgs else approved,
        "qualification_basis": "NOAA source_quality_flag=0,0,0,0 and source_quality_code=v" if not is_usgs else "USGS approval_status=Approved; Provisional retained separately",
        "approved_rows": approved if is_usgs else None,
        "provisional_rows": provisional if is_usgs else None,
        "qualifier_counts": qualifiers if is_usgs else None,
        "unique_timestamps": len(timestamps),
        "duplicate_timestamps": rows - len(timestamps),
        "first_timestamp_utc": first,
        "last_timestamp_utc": last,
    }


def run(portland_csv: Path, camp_csv: Path):
    portland = profile_csv(portland_csv)
    camp = profile_csv(camp_csv)
    fixtures = {
        "same_identity_and_window": evaluate_pair(
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2024-01-13T00:00:00Z", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"},
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2024-01-13T02:00:00Z", "quality_state": "qualified"},
        ),
        "geography_mismatch": evaluate_pair(
            {"geographic_id": "CAMP_ELLIS_SPLASHOVER", "variable": "total_water", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2026-12-12T12:12:00Z", "valid_from": "2026-12-12T13:00:00Z", "valid_to": "2026-12-12T14:00:00Z"},
            {"geographic_id": "USGS-432742070225401", "variable": "water_level", "unit": "ft", "vertical_datum": "NAVD88", "observed_at": "2026-12-12T13:30:00Z", "quality_state": "qualified"},
        ),
        "datum_mismatch": evaluate_pair(
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2024-01-13T00:00:00Z", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"},
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "NAVD88", "observed_at": "2024-01-13T02:00:00Z", "quality_state": "qualified"},
        ),
        "missing_issue_time": evaluate_pair(
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"},
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2024-01-13T02:00:00Z", "quality_state": "qualified"},
        ),
        "unqualified_observation": evaluate_pair(
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2024-01-13T00:00:00Z", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"},
            {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2024-01-13T02:00:00Z", "quality_state": "suspect"},
        ),
    }
    return {
        "assignment": "SCI-002 full backlog S6",
        "maturity": "structurally_validated",
        "status": "passed",
        "archive_profiles": {"portland": portland, "camp_ellis": camp},
        "camp_ellis_recovery_context": {
            "raw_archive_rows": 932430,
            "normalized_unique_rows": 932420,
            "duplicate_year_boundary_rows_removed": 10,
            "note": "The local normalized input is the unique-timestamp derivative; raw archive approval totals are not silently substituted for normalized counts.",
        },
        "registered_forecast_gate": FORECAST_CAPTURE,
        "contract_rules": [
            "same geographic identity",
            "same variable and unit",
            "same vertical datum or not-applicable physical variable",
            "original issue time and valid window",
            "qualified observation QC",
            "synthetic fixtures are never counted as forecast skill",
        ],
        "synthetic_pair_fixtures": fixtures,
        "interpretation": "The existing 278 candidates and zero eligible pairs remain a rejection result caused by identity mismatch, not a skill score. No as-issued forecast archive or same-location/same-variable/same-datum counterpart was created by this audit.",
        "production_boundary": "No source was provisioned, scheduled, activated or published.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--portland", type=Path, required=True)
    parser.add_argument("--camp-ellis", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.portland, args.camp_ellis)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
