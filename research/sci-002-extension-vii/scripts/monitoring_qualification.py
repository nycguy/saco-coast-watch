#!/usr/bin/env python3
"""Qualify recovered NDBC and forecast-monitoring evidence.

This reads already recovered private research files.  It reports station-scoped
observations and pairing eligibility only; it does not infer forecast skill or
convert Camp Ellis data to the Portland reference frame.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ndbc_stats(path: Path):
    try:
        import numpy as np
        from netCDF4 import Dataset, num2date
    except ImportError as exc:  # pragma: no cover - environment-dependent
        raise RuntimeError("netCDF4 and numpy are required for NDBC qualification") from exc

    windows = {
        "january_10_2024": ("2024-01-10T00:00", "2024-01-12T00:00"),
        "january_13_2024": ("2024-01-13T00:00", "2024-01-15T00:00"),
    }
    with Dataset(path) as data:
        raw_times = num2date(
            data.variables["time_waves"][:],
            data.variables["time_waves"].units,
            only_use_cftime_datetimes=False,
        )
        times = np.array([np.datetime64(t.strftime("%Y-%m-%dT%H:%M:%S")) for t in raw_times])
        hs_all = np.ma.asarray(data.variables["sea_surface_wave_significant_height"][:])
        tp_all = np.ma.asarray(data.variables["sea_surface_wave_period_at_variance_spectral_density_maximum"][:])
        tm_all = np.ma.asarray(data.variables["sea_surface_wave_mean_period_from_variance_spectral_density_second_frequency_moment"][:])
        direction_all = np.ma.asarray(data.variables["sea_surface_wave_from_direction"][:])
        qc_all = np.asarray(data.variables["sea_surface_wave_significant_height_qc"][:]).astype(str)

        def one(start: str, end: str):
            mask = (times >= np.datetime64(start)) & (times < np.datetime64(end))
            hs = hs_all[mask].compressed()
            tp = tp_all[mask].compressed()
            tm = tm_all[mask].compressed()
            direction = direction_all[mask].compressed()
            valid_times = times[mask]
            qc = collections.Counter(qc_all[mask].tolist())
            gaps = np.diff(valid_times).astype("timedelta64[m]").astype(int) if len(valid_times) > 1 else np.array([], dtype=int)
            circular = None
            if len(direction):
                radians = np.deg2rad(direction)
                circular = float(np.rad2deg(np.arctan2(np.sin(radians).mean(), np.cos(radians).mean())) % 360)
            return {
                "window_utc": [start + ":00Z", end + ":00Z"],
                "wave_records": int(mask.sum()),
                "valid_hs_records": int(len(hs)),
                "missing_wave_records": int(mask.sum() - len(hs)),
                "longest_wave_gap_minutes": int(gaps.max()) if len(gaps) else 0,
                "significant_wave_height_m": {
                    "mean": round(float(hs.mean()), 4) if len(hs) else None,
                    "p90": round(float(np.percentile(hs, 90)), 4) if len(hs) else None,
                    "max": round(float(hs.max()), 4) if len(hs) else None,
                    "max_time_utc": str(valid_times[np.ma.argmax(hs)]) + "Z" if len(hs) else None,
                },
                "peak_period_s": {
                    "mean": round(float(tp.mean()), 4) if len(tp) else None,
                    "max": round(float(tp.max()), 4) if len(tp) else None,
                },
                "mean_zero_crossing_period_s": {
                    "mean": round(float(tm.mean()), 4) if len(tm) else None,
                    "max": round(float(tm.max()), 4) if len(tm) else None,
                },
                "wave_from_direction_deg_true": {"circular_mean": round(circular, 2) if circular is not None else None},
                "significant_wave_height_qc_code_counts": dict(sorted(qc.items())),
            }

        return {
            "file": path.name,
            "sha256": sha256(path),
            "size_bytes": path.stat().st_size,
            "station": "NDBC 44007",
            "time_variable": "time_waves",
            "wave_cadence": "nominal 30 minutes",
            "windows": {name: one(*bounds) for name, bounds in windows.items()},
            "use_boundary": "offshore observations; descriptive event context only; no local runup or flood causality claim",
        }


def forecast_stats(root: Path):
    evidence = json.loads((root / "evidence.json").read_text())
    inventory = json.loads((root / "pair-inventory.json").read_text())
    statuses = collections.Counter(p.get("status") for p in inventory.get("pairs", []))
    reasons = collections.Counter(p.get("reason") for p in inventory.get("pairs", []) if p.get("reason"))
    products = []
    for forecast in evidence.get("forecasts", []):
        products.append({
            "product_id": forecast.get("product_id"),
            "geographic_id": forecast.get("geographic_id"),
            "variable": forecast.get("variable"),
            "unit": forecast.get("unit"),
            "vertical_datum": forecast.get("vertical_datum"),
            "point_count": len(forecast.get("points", [])),
            "issued_at": forecast.get("issued_at"),
        })
    return {
        "forecast_run_count": len(evidence.get("forecasts", [])),
        "observation_count": len(evidence.get("observations", [])),
        "candidate_pair_count": inventory.get("candidate_count"),
        "eligible_pair_count": inventory.get("eligible_count"),
        "pair_status_counts": dict(statuses),
        "rejection_reason_counts": dict(reasons),
        "inventory_truncated": inventory.get("truncated"),
        "products": products,
        "verification": evidence.get("verification", {}),
        "gate": "forecast skill not qualified because no geographically and temporally eligible forecast-observation pair exists",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ndbc", type=Path, required=True)
    parser.add_argument("--forecast-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {
        "assignment": "SCI-002 Extension VII",
        "maturity": "research-only / implementation-ready evidence contract",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "ndbc": ndbc_stats(args.ndbc),
        "forecast_pair_qualification": forecast_stats(args.forecast_root),
        "rights_and_reference_frames": {
            "portland": "NOAA CO-OPS 8418150, MLLW, ft",
            "camp_ellis": "USGS native NAVD88 gage height; no conversion to Portland MLLW",
            "raw_archive": "private research archive; no restricted raw publication",
        },
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
