#!/usr/bin/env python3
"""Assemble the S7 audit, owner decision queue and S8 reserve disposition."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": digest.hexdigest()}


def run(s5: Path, s6: Path, archive_root: Path, output: Path, source_audit: Path | None = None, source_contracts: Path | None = None, model_readiness: Path | None = None):
    s5_data = json.loads(s5.read_text(encoding="utf-8"))
    s6_data = json.loads(s6.read_text(encoding="utf-8"))
    source_contract_data = json.loads(source_contracts.read_text(encoding="utf-8")) if source_contracts and source_contracts.exists() else None
    model_readiness_data = json.loads(model_readiness.read_text(encoding="utf-8")) if model_readiness and model_readiness.exists() else None
    inputs = [s5, s6]
    if source_audit and source_audit.exists():
        inputs.append(source_audit)
    if source_contracts and source_contracts.exists():
        inputs.append(source_contracts)
    if model_readiness and model_readiness.exists():
        inputs.append(model_readiness)
    for name in ("portland-water-levels.csv.gz", "camp-ellis-native.csv.gz"):
        path = archive_root / name
        if path.exists():
            inputs.append(path)
    queue = [
        {"priority": "P0", "item": "Camp Ellis sensor-zero continuity", "authority_or_source": "USGS and NOAA benchmark/control records", "gate": "GATE-CAMP-ELLIS-VERTICAL", "current_status": "station identity supported; current leveling, monument, installation history and uncertainty absent", "owner_action": "Approve one bounded request or provide an authorized survey/benchmark archive", "do_not_repeat": "Do not convert native NAVD88 to Portland MLLW or retry prior blocked route without new access."},
        {"priority": "P0", "item": "Continuous modern nearshore and Saco River bathymetry", "authority_or_source": "USACE survey/XYZ route, NOAA hydrographic data, MGS qualified points", "gate": "GATE-BATHYMETRY-CONTINUITY", "current_status": "continuous model-ready surface, common vertical control, uncertainty and rights remain incomplete", "owner_action": "Approve a changed-access retrieval path for the identified USACE XYZ source or provide an authorized copy", "do_not_repeat": "The prior 403 route is not retried without changed evidence."},
        {"priority": "P0", "item": "Independent 2018 spatial validation", "authority_or_source": "USGS ScienceBase/STN or official HWM/inundation release", "gate": "GATE-HISTORICAL-SPATIAL-VALIDATION", "current_status": "event anchors exist but no geometry was materialized", "owner_action": "Approve one genuinely different catalog/download route if it exposes geometry and quality metadata", "do_not_repeat": "Do not infer flood extent from narratives, photos or point summaries."},
        {"priority": "P1", "item": "Protective crest and vertical structure evidence", "authority_or_source": "official municipal/state/USACE geometry and survey records", "gate": "GATE-INFRASTRUCTURE-IMPACT", "current_status": "ENC breakwater geometry exists; crest and vertical fields are null", "owner_action": "Provide permission-cleared crest/profile records or authorize a bounded public source check", "do_not_repeat": "Do not promote inventory geometry to overtopping or protection performance."},
        {"priority": "P1", "item": "MGS accuracy and redistribution terms", "authority_or_source": "Maine Geological Survey source documentation", "gate": "GATE-BATHYMETRY-CONTINUITY", "current_status": "point structure is qualified; accuracy and reuse terms remain unresolved", "owner_action": "Obtain source-specific accuracy/error and redistribution determination", "do_not_repeat": "Do not treat placeholders or service counts as measured RMSE."},
        {"priority": "P1", "item": "UNE monitoring reuse permission", "authority_or_source": "UNE station owners/provider terms", "gate": "GATE-UNE-REUSE", "current_status": "private research profiles qualified; written reuse permission absent", "owner_action": "Approve a permission request or retain private-only use", "do_not_repeat": "No correspondence sent by this package; no raw UNE publication."},
        {"priority": "P1", "item": "Forecast identity and skill", "authority_or_source": "same-location, same-variable, same-datum as-issued archive", "gate": "GATE-FORECAST-SKILL", "current_status": "278 candidates, zero eligible; all rejected for geographic identity mismatch", "owner_action": "Provide an authentic counterpart archive or preserve the zero-eligible gate", "do_not_repeat": "Synthetic fixtures validate the contract only and do not create skill evidence."},
        {"priority": "P2", "item": "Pavement-specific elevation qualification", "authority_or_source": "original classified LiDAR, orthophotography and roadway alignment", "gate": "GIS-005 pavement qualification", "current_status": "Eagle and Island View values are raster-derived centerline terrain observations, not pavement surveys", "owner_action": "Provide or authorize defensible pavement/cross-section evidence", "do_not_repeat": "Do not relabel centerline ground samples as pavement crowns or surveyed low points."},
    ]
    reserve = [
        {"rank": 1, "item": "Extend offshore wave QC beyond January 2024", "status": "conditional_blocked", "reason": "No additional qualified archive is present locally; no new acquisition justified without a changed source."},
        {"rank": 2, "item": "Additional roadway cross-sections", "status": "conditional_blocked", "reason": "Existing source supports terrain-centerline screening only; additional profiles would repeat the unresolved pavement gate."},
        {"rank": 3, "item": "Independent spatial event joins", "status": "blocked", "reason": "No new qualified event geometry; known STN path remains inaccessible."},
        {"rank": 4, "item": "Held-out event comparison", "status": "covered_by_existing_evidence", "reason": "Extension VIII already separates 2016-2023 development from 2024-2026 holdout descriptively; no new eligible cohort is available in this package."},
        {"rank": 5, "item": "Derivative manifest and privacy audit", "status": "completed_here", "reason": "This package records hashes, source boundaries, maturity and no private identifiers in derived outputs."},
    ]
    artifact_ledger = [sha256(path) for path in inputs]
    result = {
        "assignment": "SCI-002 full backlog S7/S8",
        "generated_at_utc": None,
        "generation_note": "Null by design so the compact decision artifact is byte-reproducible; execution time is recorded in the surrounding run log.",
        "baseline_checkpoint": "7406a92a184c76f938e70476ee16dcbd0541d2be",
        "maturity": "research-only decision package",
        "s5_summary": {"status": s5_data["status"], "checks": s5_data["checks"], "synthetic_only": True},
        "s6_summary": {"status": s6_data["status"], "archive_profiles": s6_data["archive_profiles"], "forecast_gate": s6_data["registered_forecast_gate"]},
        "source_contract_summary": {
            "source_count": len(source_contract_data["source_roles"]) if source_contract_data else None,
            "forecast_gate": source_contract_data["forecast_identity_audit"] if source_contract_data else None,
            "production_eligible": source_contract_data["production_and_rights"]["production_eligible"] if source_contract_data else None,
        },
        "model_readiness_summary": model_readiness_data["readiness"] if model_readiness_data else None,
        "decision_queue": queue,
        "reserve_queue": reserve,
        "artifact_ledger": artifact_ledger,
        "scientific_gate_summary": {
            "dynamic_site_model": "not_passed",
            "forecast_skill": "not_passed",
            "continuous_bathymetry": "not_passed",
            "independent_spatial_validation": "not_passed",
            "Camp_Ellis_sensor_zero": "not_passed",
            "pavement_specific_elevation": "not_passed",
            "synthetic_numerical_verification": "passed_as_synthetic_only",
            "monitoring_contract_audit": "passed_structural_only",
        },
        "restrictions": [
            "no production change or deployment",
            "no site dynamic model",
            "no external correspondence",
            "no recurring cost or scheduled collection",
            "no raw restricted-data publication",
            "Portland thresholds remain 12/13/14 ft MLLW only",
            "Camp Ellis remains native NAVD88 and is not threshold-transferred",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--s5", type=Path, required=True)
    parser.add_argument("--s6", type=Path, required=True)
    parser.add_argument("--archive-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-audit", type=Path)
    parser.add_argument("--source-contracts", type=Path)
    parser.add_argument("--model-readiness", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.s5, args.s6, args.archive_root, args.output, args.source_audit, args.source_contracts, args.model_readiness), indent=2, sort_keys=True))
