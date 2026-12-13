#!/usr/bin/env python3
"""Synthetic 1-D periodic shallow-water wave verification.

This is a numerical-method test, not a Saco Bay model.  The periodic linear
wave has an analytic solution, allowing convergence and conservation checks
without inventing local bathymetry, forcing, structures, or datum ties.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np


def run_case(cells: int, *, depth_m: float = 4.0, length_m: float = 1000.0, cycles: float = 1.0):
    gravity = 9.80665
    wave_speed = math.sqrt(gravity * depth_m)
    dx = length_m / cells
    # A fixed CFL makes the temporal and spatial truncation orders comparable.
    dt = 0.45 * dx / wave_speed
    steps = int(round(cycles * length_m / wave_speed / dt))
    dt = cycles * length_m / wave_speed / steps
    x = np.arange(cells, dtype=float) * dx
    wavenumber = 2.0 * math.pi / length_m
    initial = np.sin(wavenumber * x)
    previous = initial.copy()
    laplacian = np.roll(initial, -1) - 2.0 * initial + np.roll(initial, 1)
    current = initial + 0.5 * (wave_speed * dt / dx) ** 2 * laplacian
    for _ in range(1, steps):
        laplacian = np.roll(current, -1) - 2.0 * current + np.roll(current, 1)
        following = 2.0 * current - previous + (wave_speed * dt / dx) ** 2 * laplacian
        previous, current = current, following
    exact = initial * math.cos(2.0 * math.pi * cycles)
    error = float(np.sqrt(np.mean((current - exact) ** 2)))
    initial_mass = float(np.sum(initial) * dx)
    final_mass = float(np.sum(current) * dx)
    return {
        "cells": cells,
        "dx_m": dx,
        "dt_s": dt,
        "steps": steps,
        "cfl": wave_speed * dt / dx,
        "l2_error": error,
        "mass_error_m2": abs(final_mass - initial_mass),
        "analytic_solution": "eta(x,t)=sin(2*pi*x/L)*cos(2*pi*c*t/L)",
    }


def convergence(cases):
    output = []
    for coarse, fine in zip(cases, cases[1:]):
        order = math.log(coarse["l2_error"] / fine["l2_error"], 2.0)
        output.append({"coarse_cells": coarse["cells"], "fine_cells": fine["cells"], "observed_order": order})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases = [run_case(cells) for cells in (64, 128, 256, 512)]
    result = {
        "assignment": "SCI-002 full backlog S5",
        "status": "synthetic_numerical_verification_only",
        "method": "second-order explicit periodic wave-equation finite difference with analytic solution",
        "physical_parameters": {"depth_m": 4.0, "gravity_m_s2": 9.80665, "domain_length_m": 1000.0},
        "cases": cases,
        "convergence": convergence(cases),
        "pass_criteria": {"minimum_finest_pair_order": 1.7, "maximum_mass_error_m2": 1e-9},
        "limitations": [
            "Synthetic periodic domain only; no Saco Bay geometry, bathymetry, forcing, structures, datum, calibration or forecast claim.",
            "This verifies numerical behavior of a finite-difference kernel, not coastal hazard skill.",
        ],
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
