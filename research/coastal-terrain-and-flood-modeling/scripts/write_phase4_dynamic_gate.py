#!/usr/bin/env python3
"""Write the Phase IV science gate for dynamic-model execution."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PHASE4 = ROOT / "processed" / "phase4"


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def main() -> None:
    coverage = read(PHASE4 / "phase4-coverage-audit.json")
    datum = read(PHASE4 / "vertical-datum-audit.json")
    benchmark = read(ROOT / "processed" / "numerical-benchmark" / "numerical-benchmark-results.json")
    gate = coverage["release_gate"]
    result = {
        "assignment_id": "GIS-004",
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scientific_status": "prerequisite qualification complete; actual dynamic model execution gated",
        "input_evidence": {
            "coverage_audit": "processed/phase4/phase4-coverage-audit.json",
            "vertical_datum_audit": "processed/phase4/vertical-datum-audit.json",
            "synthetic_benchmark": "processed/numerical-benchmark/numerical-benchmark-results.json",
        },
        "prerequisite_gates": {
            "authoritative_water_geometry": gate["authoritative_water_geometry_passed"],
            "continuous_local_bathymetry": gate["continuous_local_bathymetry_passed"],
            "common_vertical_reference": datum["vertical_datum_gate_passed"],
            "independent_dynamic_validation": False,
        },
        "deterministic_benchmark": {
            "executed": True,
            "all_passed": benchmark["all_passed"],
            "scientific_status": benchmark["scientific_status"],
        },
        "actual_data_dynamic_model": {
            "executed": False,
            "reason": "Execution is prohibited until continuous local bathymetry, a defensible common vertical reference, and independent observations for calibration/validation are established.",
            "not_a_forecast": True,
        },
        "release_gate_passed": False,
        "remaining_blockers": [
            "Continuous local bathymetry/elevation coverage across the computational domain is not established.",
            "The Camp Ellis radar native reference is identified as NAVD88, but a direct sensor-zero benchmark tie is not established.",
            "No independent observed historical event dataset has been qualified for dynamic calibration and validation.",
        ],
    }
    out = PHASE4 / "dynamic-model-gate.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
