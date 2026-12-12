#!/usr/bin/env python3
"""Dependency-free linear-wave and runup benchmark calculations.

These are bounded analytical/synthetic benchmarks. They are not an actual-site
Saco Bay model and do not contain the undocumented NOAA nomogram coefficients.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

G = 9.80665


def solve_wavenumber(period_s: float, depth_m: float, *, tolerance: float = 1e-12) -> float:
    if not (math.isfinite(period_s) and period_s > 0 and math.isfinite(depth_m) and depth_m > 0):
        raise ValueError("period and depth must be positive finite values")
    omega = 2 * math.pi / period_s
    k = max(omega * omega / G, omega / math.sqrt(G * depth_m))
    for _ in range(100):
        kh = k * depth_m
        tanh_kh = math.tanh(kh)
        f = G * k * tanh_kh - omega * omega
        derivative = G * (tanh_kh + kh / math.cosh(kh) ** 2)
        step = f / derivative
        candidate = k - step
        if candidate <= 0 or not math.isfinite(candidate):
            candidate = k / 2
        if abs(candidate - k) <= tolerance * max(1.0, k):
            return candidate
        k = candidate
    raise ArithmeticError("dispersion solver did not converge")


def group_velocity(period_s: float, depth_m: float) -> float:
    k = solve_wavenumber(period_s, depth_m)
    c = (2 * math.pi / period_s) / k
    kh = k * depth_m
    n = 0.5 * (1 + (2 * kh) / math.sinh(2 * kh))
    return n * c


def transform_wave(height_m: float, period_s: float, depth_from_m: float, depth_to_m: float, direction_from_deg: float = 0.0) -> dict[str, float]:
    if not math.isfinite(height_m) or height_m < 0:
        raise ValueError("height must be finite and non-negative")
    if not 0 <= direction_from_deg < 90:
        raise ValueError("direction must be in [0, 90) degrees for this benchmark")
    c_from = group_velocity(period_s, depth_from_m)
    c_to = group_velocity(period_s, depth_to_m)
    theta_from = math.radians(direction_from_deg)
    sine_to = (c_to / c_from) * math.sin(theta_from)
    if abs(sine_to) >= 1:
        raise ValueError("refracted ray does not reach target depth under Snell's law")
    theta_to = math.asin(sine_to)
    shoaling = math.sqrt(c_from / c_to)
    refraction = math.sqrt(math.cos(theta_from) / math.cos(theta_to))
    unconstrained = height_m * shoaling * refraction
    breaker_limit = 0.78 * depth_to_m
    return {
        "height_input_m": height_m,
        "height_unconstrained_m": unconstrained,
        "height_breaking_limited_m": min(unconstrained, breaker_limit),
        "group_velocity_from_mps": c_from,
        "group_velocity_to_mps": c_to,
        "shoaling_coefficient": shoaling,
        "refraction_coefficient": refraction,
        "direction_to_deg": math.degrees(theta_to),
        "breaker_limit_m": breaker_limit,
    }


def stockdon_runup_2pct(height_m: float, period_s: float, beach_slope: float) -> float:
    if not (math.isfinite(height_m) and height_m > 0 and math.isfinite(period_s) and period_s > 0 and math.isfinite(beach_slope) and beach_slope > 0):
        raise ValueError("height, period and slope must be positive finite values")
    deepwater_length = G * period_s * period_s / (2 * math.pi)
    return 1.1 * (0.35 * beach_slope * math.sqrt(height_m * deepwater_length) + math.sqrt(height_m * deepwater_length * (0.563 * beach_slope**2 + 0.004)))


def run_benchmarks() -> dict[str, Any]:
    dispersion = solve_wavenumber(10.0, 20.0)
    transformation = transform_wave(2.0, 10.0, 30.0, 8.0, 25.0)
    runup = stockdon_runup_2pct(2.0, 10.0, 0.04)
    return {
        "schema_version": 1,
        "benchmark_status": "executed_synthetic_cases",
        "assumptions": [
            "Linear Airy dispersion with constant depth in each segment.",
            "No current, dissipation, bottom friction, wave setup or directional spreading in the transformation benchmark.",
            "Energy-flux shoaling and Snell-law refraction are used only as bounded analytical checks.",
            "The breaker index 0.78 is a generic depth-limited constraint, not a Saco calibration.",
            "Stockdon runup is a published empirical relationship evaluated on synthetic inputs, not a forecast."
        ],
        "cases": {
            "dispersion": {
                "period_s": 10.0,
                "depth_m": 20.0,
                "wavenumber_m_inverse": dispersion,
                "dispersion_relative_residual": G * dispersion * math.tanh(dispersion * 20.0) / (2 * math.pi / 10.0) ** 2 - 1,
            },
            "shoaling_refraction": transformation,
            "stockdon_runup": {
                "height_m": 2.0,
                "period_s": 10.0,
                "beach_slope": 0.04,
                "runup_r2pct_m": runup,
            },
            "resolution_sensitivity": {
                "depths_m": [30.0, 20.0, 12.0, 8.0],
                "heights_m": [transform_wave(2.0, 10.0, 30.0, d, 25.0)["height_breaking_limited_m"] for d in [30.0, 20.0, 12.0, 8.0]],
            },
        },
        "not_claimed": [
            "No site-specific bathymetry transformation was run.",
            "No overtopping discharge was computed.",
            "No splashover threshold or undocumented nomogram coefficient was reconstructed.",
            "No operational prediction skill or calibration result is supported."
        ]
    }


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(run_benchmarks(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
