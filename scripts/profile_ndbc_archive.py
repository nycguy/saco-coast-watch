#!/usr/bin/env python3
"""Profile acquired NCEI/NDBC netCDF files without changing them."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from netCDF4 import Dataset, num2date


def nonmissing_count(values):
    try:
        return int(values.count())
    except AttributeError:
        return sum(1 for value in values if isinstance(value, (int, float)) and math.isfinite(value))


def profile(path: Path) -> dict:
    result = {"path": str(path), "file": path.name, "bytes": path.stat().st_size, "variables": {}, "global_attributes": {}}
    with Dataset(path) as dataset:
        for name in dataset.ncattrs():
            value = getattr(dataset, name)
            result["global_attributes"][name] = value.item() if hasattr(value, "item") else str(value)
        for name, variable in dataset.variables.items():
            info = {"dimensions": list(variable.dimensions), "shape": list(variable.shape), "dtype": str(variable.dtype)}
            for attr in ("long_name", "standard_name", "units", "_FillValue", "valid_min", "valid_max", "coordinates"):
                if hasattr(variable, attr):
                    value = getattr(variable, attr)
                    info[attr] = value.item() if hasattr(value, "item") else str(value)
            if variable.ndim == 1 and variable.shape and variable.shape[0] <= 200000:
                try:
                    values = variable[:]
                    info["nonmissing_count"] = nonmissing_count(values)
                    info["masked_count"] = int(values.size - values.count()) if hasattr(values, "size") else None
                except Exception as exc:
                    info["read_error"] = f"{type(exc).__name__}: {exc}"
            result["variables"][name] = info
        time_coverages = {}
        for candidate in ("time", "time_waves", "time_wpm_20", "timem"):
            if candidate in dataset.variables:
                variable = dataset.variables[candidate]
                try:
                    values = num2date(variable[:], variable.units, getattr(variable, "calendar", "standard"), only_use_cftime_datetimes=False, only_use_python_datetimes=True)
                    time_coverages[candidate] = {"start": str(values[0]), "end": str(values[-1]), "records": len(values)}
                except Exception as exc:
                    time_coverages[candidate] = {"error": f"{type(exc).__name__}: {exc}"}
        if time_coverages:
            result["time_coverages"] = time_coverages
        result["qc_variables"] = sorted(name for name in dataset.variables if name.endswith("_qc") or name.endswith("_detail_qc") or name.endswith("_release"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, default=Path("phase2-analysis/ndbc-profiles.json"))
    args = parser.parse_args()
    paths = sorted(args.root.rglob("*.nc"))
    result = [profile(path) for path in paths]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"schema_version": 1, "station": "44007", "files": result}, indent=2, default=str) + "\n")
    print(json.dumps({"files": len(result), "bytes": sum(item["bytes"] for item in result)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
