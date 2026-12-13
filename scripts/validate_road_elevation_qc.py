#!/usr/bin/env python3
"""Validate the permission-cleared GIS-005 roadway QC consumer contract."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


HANDOFF_CHECKPOINT = "3b171b69d7a2b136b3c35e31d8403ce78c054f6d"
EXPECTED_TARGETS = {
    "Eagle Avenue": (103722, 2.680000066757202, 8.792651137654861),
    "Island View Avenue": (104666, 2.9000000953674316, 9.514436008423331),
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate(root: Path) -> dict[str, Any]:
    qc = read_json(root / "data/research/gis-005/road-elevation-qc.json")
    candidates = read_json(root / "data/research/gis-005/road-low-points.geojson")
    failures: list[str] = []

    if qc.get("task") != "ENG-009":
        failures.append("roadway QC consumer task is not ENG-009")
    if qc.get("status") != "research_only":
        failures.append("roadway QC consumer is not research-only")
    if qc.get("handoff", {}).get("checkpoint") != HANDOFF_CHECKPOINT:
        failures.append("roadway QC handoff is not pinned to checkpoint 3b171b69")

    source = qc.get("source", {})
    if source.get("source_crs") != "EPSG:26919":
        failures.append("roadway QC horizontal CRS is not EPSG:26919")
    if source.get("horizontal_units") != "metres" or source.get("elevation_units") != "metres":
        failures.append("roadway QC units are not metres")
    if "NAVD88" not in str(source.get("vertical_reference")):
        failures.append("roadway QC vertical reference does not retain NAVD88")
    if source.get("sampling_method") != "native-grid nearest neighbor":
        failures.append("roadway QC sampling method is not native-grid nearest neighbor")
    if "NoData" not in str(source.get("missing_value_policy")) or "bridge" not in str(source.get("missing_value_policy")):
        failures.append("roadway QC missing-value policy is not fail-closed")
    if source.get("source_precedence") != {"2": "NOAA 2022-2023", "1": "USGS 2020", "0": "NoData"}:
        failures.append("roadway QC source precedence is not explicit")

    semantics = qc.get("semantics", {})
    if semantics.get("terrain_centerline_candidate", {}).get("value") is not True:
        failures.append("terrain-centerline candidate semantic is not explicit")
    if semantics.get("near_intersection", {}).get("values") != ["confirmed", "not_assessed"]:
        failures.append("near-intersection semantic is not bounded")
    if semantics.get("pavement_survey", {}).get("value") is not False:
        failures.append("unsupported pavement-survey semantic is not fail-closed")
    if semantics.get("operational_use") != "disabled":
        failures.append("roadway QC operational use is not disabled")

    audit = qc.get("audit", {})
    for key, expected in {
        "candidate_count": 145,
        "exact_composite_matches_at_1e-5_m": 145,
        "missing_composite_samples": 0,
        "max_abs_difference_m": 0.0,
    }.items():
        if audit.get(key) != expected:
            failures.append(f"roadway QC audit {key} is {audit.get(key)!r}, expected {expected!r}")
    if audit.get("source_code_counts") != {"2": 145}:
        failures.append("roadway QC audit does not preserve NOAA code-2 precedence for all candidates")

    features = candidates.get("features", [])
    if len(features) != 145:
        failures.append(f"roadway candidate feature count is {len(features)}, expected 145")
    by_objectid = {feature.get("properties", {}).get("objectid"): feature for feature in features}
    targets = {item.get("road_name"): item for item in qc.get("targets", [])}
    if set(targets) != set(EXPECTED_TARGETS):
        failures.append("roadway QC target set does not contain exactly Eagle Avenue and Island View Avenue")
    for road, (objectid, expected_m, expected_ft) in EXPECTED_TARGETS.items():
        target = targets.get(road, {})
        feature = by_objectid.get(objectid, {})
        value = feature.get("properties", {}).get("elevation_m_navd88")
        if target.get("objectid") != objectid or feature.get("properties", {}).get("road_name") != road:
            failures.append(f"{road} object identity is not preserved")
        if value != expected_m or target.get("elevation_m_navd88") != expected_m:
            failures.append(f"{road} terrain value changed")
        if target.get("elevation_ft_navd88") != expected_ft:
            failures.append(f"{road} explicit feet conversion changed")
        if target.get("near_intersection") != "confirmed":
            failures.append(f"{road} near-intersection interpretation is not confirmed")
        if target.get("pavement_survey") is not False:
            failures.append(f"{road} pavement-survey state is not unsupported")
        if not isinstance(target.get("cell_center_offset_m"), (int, float)):
            failures.append(f"{road} cell-center offset is missing")

    result = {
        "status": "passed" if not failures else "failed",
        "candidate_count": len(features),
        "target_count": len(targets),
        "handoff_checkpoint": qc.get("handoff", {}).get("checkpoint"),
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
