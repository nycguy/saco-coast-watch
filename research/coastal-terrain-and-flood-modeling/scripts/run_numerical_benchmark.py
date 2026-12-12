#!/usr/bin/env python3
"""Run deterministic wetting/drying benchmarks for the Phase III handoff.

This is deliberately a small research benchmark. It tests a prescribed-stage
cellular wetting/drying kernel and does not claim to be a coastal forecast
model or a substitute for SFINCS, SWAN, HEC-RAS, XBeach, or another solver.
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "processed" / "numerical-benchmark"


def wet_cells(terrain: np.ndarray, stage: float, seed: np.ndarray) -> np.ndarray:
    """Return stage-reachable cells using four-neighbor wetting/drying."""
    traversable = np.isfinite(terrain) & (terrain <= stage)
    reachable = np.zeros(terrain.shape, dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for r, c in zip(*np.where(seed & traversable)):
        reachable[r, c] = True
        q.append((int(r), int(c)))
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < terrain.shape[0] and 0 <= cc < terrain.shape[1]:
                if traversable[rr, cc] and not reachable[rr, cc]:
                    reachable[rr, cc] = True
                    q.append((rr, cc))
    return reachable


def case_still_water() -> dict:
    terrain = np.zeros((4, 5), dtype=float)
    seed = np.zeros_like(terrain, dtype=bool)
    seed[:, 0] = True
    wet = wet_cells(terrain, 0.0, seed)
    return {
        "name": "still_water_equilibrium",
        "expected_wet_cells": 20,
        "actual_wet_cells": int(wet.sum()),
        "passed": bool(wet.sum() == 20),
    }


def case_barrier_and_saddle() -> dict:
    terrain = np.array(
        [
            [0.0, 2.0, 0.5, 0.5, 0.5, 0.5],
            [0.0, 2.0, 0.5, 0.5, 0.5, 0.5],
            [0.0, 1.5, 0.5, 0.5, 0.5, 0.5],
            [0.0, 2.0, 0.5, 0.5, 0.5, 0.5],
        ]
    )
    seed = np.zeros_like(terrain, dtype=bool)
    seed[:, 0] = True
    below_saddle = wet_cells(terrain, 1.0, seed)
    at_saddle = wet_cells(terrain, 1.5, seed)
    return {
        "name": "barrier_and_saddle",
        "expected_below_saddle_interior": 0,
        "actual_below_saddle_interior": int(below_saddle[1:3, 1:5].sum()),
        "expected_at_saddle_interior": 17,
        "actual_at_saddle_interior": int(at_saddle[:, 1:6].sum()),
        "passed": bool(below_saddle[:, 1:6].sum() == 0 and at_saddle[:, 1:6].sum() == 17),
    }


def case_ramp_monotonicity() -> dict:
    terrain = np.array(
        [
            [0.0, 0.2, 0.2, 1.0, 0.2],
            [0.0, 0.2, 0.8, 1.0, 0.2],
            [0.0, 0.2, 0.8, 0.8, 0.2],
            [0.0, 0.2, 0.2, 0.2, 0.2],
        ]
    )
    seed = np.zeros_like(terrain, dtype=bool)
    seed[:, 0] = True
    stages = [0.0, 0.2, 0.8, 1.0]
    counts = [int(wet_cells(terrain, stage, seed).sum()) for stage in stages]
    return {
        "name": "stage_ramp_monotonicity",
        "stages": stages,
        "wet_cell_counts": counts,
        "passed": counts == sorted(counts),
    }


def main() -> None:
    cases = [case_still_water(), case_barrier_and_saddle(), case_ramp_monotonicity()]
    result = {
        "schema_version": 1,
        "model_class": "prescribed-stage four-neighbor wetting/drying benchmark",
        "scientific_status": "synthetic numerical benchmark only",
        "not_a_forecast": True,
        "cases": cases,
        "all_passed": all(case["passed"] for case in cases),
        "limitations": [
            "No momentum equation, friction, wave forcing, drainage, or mass-conserving volume solver is implemented.",
            "The benchmark verifies deterministic wet/dry and barrier behavior only.",
            "It does not represent Saco Bay or any observed historical event.",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "numerical-benchmark-results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if not result["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
