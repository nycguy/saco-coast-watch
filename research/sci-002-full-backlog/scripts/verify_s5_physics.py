#!/usr/bin/env python3
"""Research-only S5 verification harness.

This file deliberately contains no Saco site model.  It exercises two small
deterministic kernels that are useful for qualifying implementation methods:
native-grid connectivity semantics and a periodic first-order finite-volume
transport scheme.  The results are synthetic numerical benchmarks, not site
observations or coastal forecasts.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable


def neighbours(row: int, col: int, rows: int, cols: int, diagonal: bool):
    offsets = ((-1, 0), (1, 0), (0, -1), (0, 1))
    if diagonal:
        offsets += ((-1, -1), (-1, 1), (1, -1), (1, 1))
    for dr, dc in offsets:
        rr, cc = row + dr, col + dc
        if 0 <= rr < rows and 0 <= cc < cols:
            yield rr, cc


def connected_land(elevation, valid, threshold: float, diagonal: bool, seed):
    rows, cols = len(elevation), len(elevation[0])
    sr, sc = seed
    if not valid[sr][sc] or elevation[sr][sc] > threshold:
        return set()
    reached = {(sr, sc)}
    pending = [(sr, sc)]
    while pending:
        row, col = pending.pop()
        for rr, cc in neighbours(row, col, rows, cols, diagonal):
            if (rr, cc) in reached or not valid[rr][cc]:
                continue
            if elevation[rr][cc] <= threshold:
                reached.add((rr, cc))
                pending.append((rr, cc))
    return reached


def static_connectivity_benchmarks():
    diagonal_grid = [
        [0.0, 2.0, 2.0],
        [2.0, 0.0, 2.0],
        [2.0, 2.0, 0.0],
    ]
    valid = [[True] * 3 for _ in range(3)]
    barrier_grid = [[0.0, 0.0, 0.0, 0.0]]
    barrier_valid = [[True, True, False, True]]
    boundary_grid = [[0.0, 0.0], [0.0, 1.0]]
    boundary_valid = [[True, True], [True, True]]
    return {
        "diagonal_corner_case": {
            "four_neighbor_reached": len(connected_land(diagonal_grid, valid, 0.0, False, (0, 0))),
            "eight_neighbor_reached": len(connected_land(diagonal_grid, valid, 0.0, True, (0, 0))),
            "expected": {"four_neighbor_reached": 1, "eight_neighbor_reached": 3},
            "purpose": "Diagonal contact is connected only under the explicitly selected 8-neighbor rule.",
        },
        "nodata_barrier": {
            "reached": len(connected_land(barrier_grid, barrier_valid, 0.0, False, (0, 0))),
            "expected": 2,
            "purpose": "NoData is an unavailable cell and cannot be traversed or silently filled.",
        },
        "inclusive_threshold_boundary": {
            "at_exact_level": len(connected_land(boundary_grid, boundary_valid, 1.0, False, (0, 0))),
            "just_below_level": len(connected_land(boundary_grid, boundary_valid, 0.999999, False, (0, 0))),
            "expected": {"at_exact_level": 4, "just_below_level": 3},
            "purpose": "Static masks use inclusive <= threshold semantics; this is not a flood forecast.",
        },
    }


def upwind_periodic(values: list[float], speed: float, dx: float, dt: float) -> list[float]:
    if speed < 0:
        raise ValueError("benchmark only implements non-negative speed")
    nu = speed * dt / dx
    if nu > 1.0 + 1e-12:
        raise ValueError("CFL number exceeds one")
    return [value - nu * (value - values[(i - 1) % len(values)]) for i, value in enumerate(values)]


def transport_case(n: int, final_time: float = 0.25, cfl: float = 0.4):
    speed = 1.0
    dx = 1.0 / n
    steps = math.ceil(final_time / (cfl * dx / speed))
    dt = final_time / steps
    x = [(i + 0.5) * dx for i in range(n)]
    initial = [math.sin(2.0 * math.pi * xx) for xx in x]
    values = initial[:]
    for _ in range(steps):
        values = upwind_periodic(values, speed, dx, dt)
    exact = [math.sin(2.0 * math.pi * ((xx - speed * final_time) % 1.0)) for xx in x]
    l2 = math.sqrt(sum((a - b) ** 2 for a, b in zip(values, exact)) / n)
    mass_error = abs(dx * sum(values) - dx * sum(initial))
    constant = [3.25] * n
    constant_after = constant[:]
    for _ in range(steps):
        constant_after = upwind_periodic(constant_after, speed, dx, dt)
    constant_error = max(abs(v - 3.25) for v in constant_after)
    return {
        "cells": n,
        "steps": steps,
        "dt": dt,
        "cfl": speed * dt / dx,
        "l2_error": l2,
        "mass_error": mass_error,
        "constant_state_error": constant_error,
    }


def transport_benchmarks():
    cases = [transport_case(n) for n in (40, 80, 160)]
    ratios = [cases[i - 1]["l2_error"] / cases[i]["l2_error"] for i in range(1, len(cases))]
    return {
        "scheme": "periodic first-order upwind finite-volume transport",
        "synthetic_only": True,
        "cases": cases,
        "error_refinement_ratios": ratios,
        "acceptance": {
            "mass_error_max": max(case["mass_error"] for case in cases),
            "constant_state_error_max": max(case["constant_state_error"] for case in cases),
            "refinement_ratios": ratios,
            "refinement_is_decreasing": all(b < a for a, b in zip([c["l2_error"] for c in cases], [c["l2_error"] for c in cases][1:])),
        },
        "not_site_validation": "No Saco bathymetry, forcing, structures, datum transform or observed wave data are used.",
    }


def run():
    static = static_connectivity_benchmarks()
    transport = transport_benchmarks()
    checks = {
        "diagonal_4_vs_8": static["diagonal_corner_case"]["four_neighbor_reached"] == 1 and static["diagonal_corner_case"]["eight_neighbor_reached"] == 3,
        "nodata_barrier": static["nodata_barrier"]["reached"] == 2,
        "inclusive_boundary": static["inclusive_threshold_boundary"]["at_exact_level"] == 4 and static["inclusive_threshold_boundary"]["just_below_level"] == 3,
        "mass_conservation": transport["acceptance"]["mass_error_max"] < 1e-12,
        "constant_state": transport["acceptance"]["constant_state_error_max"] < 1e-12,
        "refinement": transport["acceptance"]["refinement_is_decreasing"],
    }
    return {
        "assignment": "SCI-002 full backlog S5",
        "maturity": "synthetic_numerical_benchmark",
        "status": "passed" if all(checks.values()) else "failed",
        "checks": checks,
        "static_connectivity": static,
        "transport": transport,
        "scientific_boundary": "Synthetic verification only. Does not qualify a dynamic Saco model, wave/runup method, flood forecast or production feature.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(run(), indent=2, sort_keys=True))
