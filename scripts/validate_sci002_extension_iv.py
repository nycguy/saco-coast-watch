#!/usr/bin/env python3
"""Validate the bounded, research-only SCI-002 Extension IV consumer contract."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


HANDOFF_CHECKPOINT = "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40"
CONTRACT_PATH = "data/research/sci-002-extension-iv/pavement-ground-consumer.json"
REQUIRED_PROFILE_COLUMNS = [
    "road",
    "distance_m",
    "x_epsg26919",
    "y_epsg26919",
    "pavement_status",
    "left_offset_m",
    "right_offset_m",
    "width_m",
]
EXPECTED_SOURCE_HASHES = {
    "report": "45af06cc5f6df35c0938923e8359ca47f28d26bd933a6835ec333d56e6b2e830",
    "source_manifest": "5d5205aab3357c48cae65bb92310d613f579ae0f21505c4aa76ffc9501c47796",
    "pavement_metrics": "7991d27cbcb11ca688cd24a4630ff0a157e7c7a075f083f1524129b413d844da",
    "pavement_profile": "f8bab9126e56a70d0b8cfff98081bb169c1bf261b3588d957ee0243238a12216",
    "municipal_comparison": "b25c600d34c7a8870ae4d95213be5b79db9bdcbe314e0831a878f3d4a92994fc",
    "producer_test": "2f7ba80be152e1798cb9c75b87bd33d3852d0678e04b6fd7a24600bf6828e540",
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _same(actual: Any, expected: Any, label: str, failures: list[str]) -> None:
    if actual != expected:
        failures.append(f"{label} is {actual!r}, expected {expected!r}")


def _contains(value: Any, required: str, label: str, failures: list[str]) -> None:
    if required not in str(value):
        failures.append(f"{label} does not contain {required!r}")


def validate(root: Path) -> dict[str, Any]:
    contract = read_json(root / CONTRACT_PATH)
    failures: list[str] = []

    _same(contract.get("schema_version"), 1, "schema_version", failures)
    _same(contract.get("task"), "ENG-009", "task", failures)
    _same(contract.get("status"), "research_only", "status", failures)
    _same(contract.get("operational_use"), "disabled", "operational_use", failures)

    handoff = contract.get("handoff", {})
    _same(handoff.get("checkpoint"), HANDOFF_CHECKPOINT, "handoff checkpoint", failures)
    _same(handoff.get("branch"), "research/coastal-science-campaign-2", "handoff branch", failures)
    _same(handoff.get("qualification"), "qualified_compact_research_handoff", "handoff qualification", failures)
    _same(handoff.get("producer_test_count"), 4, "producer test count", failures)
    for key in ("report", "producer_script", "producer_test"):
        if not isinstance(handoff.get(key), str) or not handoff[key]:
            failures.append(f"handoff {key} is missing")

    rights = contract.get("rights_and_bytes", {})
    _same(rights.get("raw_source_bytes_committed"), False, "raw source byte policy", failures)
    _same(rights.get("public_sources"), True, "public source qualification", failures)
    _same(rights.get("unpublished_underlying_layers_redistributed"), False, "unpublished layer policy", failures)
    hashes = rights.get("source_output_sha256", {})
    for name, expected_hash in EXPECTED_SOURCE_HASHES.items():
        value = hashes.get(name)
        _same(value, expected_hash, f"source output hash {name}", failures)
    _contains(rights.get("derived_outputs"), "Compact derived", "derived output policy", failures)

    provenance = contract.get("provenance", {})
    for key, expected in {
        "road_alignment_crs": "EPSG:26919",
        "orthophoto_crs": "EPSG:26919",
        "lidar_source_horizontal_crs": "EPSG:3857",
        "lidar_analysis_crs": "EPSG:26919",
        "horizontal_units": "metres",
        "elevation_units": "metres",
        "classification_filter": "ASPRS class 2 only",
    }.items():
        _same(provenance.get(key), expected, f"provenance {key}", failures)
    _same(provenance.get("lidar_leaves"), ["10-310-298-506", "10-310-299-506", "10-311-298-506", "10-311-299-506"], "LiDAR leaves", failures)
    _contains(provenance.get("vertical_reference_limitation"), "does not declare a vertical CRS", "EPT vertical limitation", failures)
    _contains(provenance.get("vertical_reference_limitation"), "do not infer or apply a new vertical transformation", "EPT transformation restriction", failures)

    profile = contract.get("profile_schema", {})
    _same(profile.get("columns"), REQUIRED_PROFILE_COLUMNS, "profile columns", failures)
    _same(profile.get("row_count"), 111, "profile row count", failures)
    _same(profile.get("station_step_m"), 3.0, "profile station step", failures)
    _same(profile.get("status_values"), ["supported", "ambiguous_or_not_visible"], "profile status values", failures)
    _contains(profile.get("ambiguous_policy"), "never bridge", "ambiguous station policy", failures)

    expected_roads = {
        "Eagle Avenue": {
            "candidate_m": 2.680000066757202,
            "candidate_ft": 8.792651137654861,
            "supported": 55,
            "ambiguous": 2,
            "total": 57,
            "left": -2.8,
            "right": 3.65,
            "access": {
                "point_count": 64,
                "min_m": 2.65,
                "p05_m": 2.6715,
                "median_m": 2.8,
                "mean_m": 2.9575,
                "p95_m": 3.4685,
                "max_m": 3.57,
                "median_ft": 9.19,
            },
            "interior": {
                "point_count": 1848,
                "min_m": 4.07,
                "p05_m": 4.49,
                "median_m": 5.06,
                "mean_m": 5.0146,
                "p95_m": 5.49,
                "max_m": 5.69,
                "median_ft": 16.6,
            },
            "all_count": 2098,
        },
        "Island View Avenue": {
            "candidate_m": 2.9000000953674316,
            "candidate_ft": 9.514436008423331,
            "supported": 46,
            "ambiguous": 8,
            "total": 54,
            "left": -4.075,
            "right": 3.5,
            "access": {
                "point_count": 74,
                "min_m": 2.84,
                "p05_m": 2.87,
                "median_m": 2.94,
                "mean_m": 2.9485,
                "p95_m": 3.03,
                "max_m": 3.13,
                "median_ft": 9.65,
            },
            "interior": {
                "point_count": 1833,
                "min_m": 3.28,
                "p05_m": 3.97,
                "median_m": 4.39,
                "mean_m": 4.8584,
                "p95_m": 6.85,
                "max_m": 7.02,
                "median_ft": 14.4,
            },
            "all_count": 2172,
        },
    }

    roads = contract.get("roads", {})
    _same(set(roads), set(expected_roads), "road set", failures)
    for road, expected in expected_roads.items():
        entry = roads.get(road, {})
        _same(entry.get("terrain_centerline_candidate_m_navd88"), expected["candidate_m"], f"{road} candidate metres", failures)
        _same(entry.get("terrain_centerline_candidate_ft_navd88"), expected["candidate_ft"], f"{road} candidate feet", failures)
        _same(entry.get("near_intersection"), "confirmed", f"{road} near-intersection status", failures)
        _same(entry.get("pavement_supported_ground_check"), "research_only", f"{road} pavement check status", failures)
        _same(entry.get("pavement_survey"), False, f"{road} pavement survey status", failures)
        station = entry.get("orthophoto_stations", {})
        for key, value in {"supported": expected["supported"], "ambiguous_or_not_visible": expected["ambiguous"], "total": expected["total"], "median_band_left_offset_m": expected["left"], "median_band_right_offset_m": expected["right"]}.items():
            _same(station.get(key), value, f"{road} stations {key}", failures)
        _same(station.get("supported", 0) + station.get("ambiguous_or_not_visible", 0), station.get("total"), f"{road} station accounting", failures)
        windows = entry.get("windows", {})
        for window_name, expected_window in (("access_0_15m", expected["access"]), ("interior_20m_to_end_minus_10m", expected["interior"])):
            actual = windows.get(window_name, {})
            for key, value in expected_window.items():
                _same(actual.get(key), value, f"{road} {window_name} {key}", failures)
            if actual.get("point_count", 0) <= 0:
                failures.append(f"{road} {window_name} has no class-2 points")
        if windows.get("access_0_15m", {}).get("median_m", 0) >= windows.get("interior_20m_to_end_minus_10m", {}).get("median_m", 0):
            failures.append(f"{road} access/interior distinction is not preserved")
        _same(windows.get("all_band", {}).get("point_count"), expected["all_count"], f"{road} all-band class-2 count", failures)

    comparison = contract.get("municipal_comparison", {})
    expected_layers = {
        "HAT": {"Eagle Avenue": 0.0, "Island View Avenue": 0.0},
        "HAT_plus_1_6_feet": {"Eagle Avenue": 0.0, "Island View Avenue": 0.0},
        "HAT_plus_3_9_feet": {"Eagle Avenue": 9.995, "Island View Avenue": 16.559},
    }
    _same(comparison.get("public_geometry_layers"), expected_layers, "public comparison scenarios", failures)
    expected_city = {
        "one_percent_storm_surge_plus_1_6_ft": {"Eagle Avenue": 39.7, "Island View Avenue": 65.5},
        "one_percent_storm_surge_plus_3_0_ft": {"Eagle Avenue": 52.8, "Island View Avenue": 81.9},
    }
    _same(comparison.get("city_plan_reported_roadway_lengths_ft"), expected_city, "City plan scenarios", failures)
    _contains(comparison.get("scenario_control"), "distinct products", "scenario distinction", failures)
    _same(comparison.get("not_a_pavement_or_flood_claim"), True, "comparison claim restriction", failures)

    controls = " ".join(contract.get("interpretation_controls", []))
    for required in ("not a pavement", "0-15 m access window", "Class-2 counts", "never bridged", "No road closure", "No production threshold"):
        _contains(controls, required, "interpretation controls", failures)

    result = {
        "status": "passed" if not failures else "failed",
        "handoff_checkpoint": handoff.get("checkpoint"),
        "road_count": len(roads),
        "profile_row_count": profile.get("row_count"),
        "failures": failures,
    }
    if failures:
        raise ValueError(json.dumps(result, sort_keys=True))
    return result


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(validate(args.root), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
