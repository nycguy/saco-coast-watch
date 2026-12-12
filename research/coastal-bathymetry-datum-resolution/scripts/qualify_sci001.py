#!/usr/bin/env python3
"""Qualify SCI-001 NOAA BAG coverage against the Saco Pilot 01 AOIs.

The script intentionally treats BAG NoData as uncovered area.  It never
converts MLLW depths to NAVD88 and never promotes a catalog footprint or a
resampled image-service overview to surveyed coverage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.geometry import shape


NO_DATA_FALLBACK = 1_000_000.0


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_aoi(path: Path) -> tuple[Any, str]:
    document = json.loads(path.read_text())
    crs = document.get("crs", {}).get("properties", {}).get("name", "")
    if crs != "EPSG:26919":
        raise ValueError(f"unexpected AOI CRS for {path}: {crs!r}")
    return shape(document["features"][0]["geometry"]), crs


def qualify_raster(path: Path, aois: dict[str, Any]) -> dict[str, Any]:
    with rasterio.open(path) as dataset:
        nodata = dataset.nodata if dataset.nodata is not None else NO_DATA_FALLBACK
        values = dataset.read(1, masked=False)
        valid = np.isfinite(values) & (values != nodata)
        record: dict[str, Any] = {
            "file": path.name,
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "crs": str(dataset.crs),
            "resolution_m": [float(dataset.res[0]), float(dataset.res[1])],
            "shape": [int(dataset.height), int(dataset.width)],
            "nodata": float(nodata),
            "band_count": int(dataset.count),
            "bounds": [float(v) for v in dataset.bounds],
            "aoi": {},
        }
        uncertainty = dataset.read(2, masked=False) if dataset.count > 1 else None
        for name, geometry in aois.items():
            inside = geometry_mask(
                [geometry],
                out_shape=(dataset.height, dataset.width),
                transform=dataset.transform,
                invert=True,
                all_touched=False,
            )
            total_pixels = int(inside.sum())
            valid_inside = inside & valid
            valid_pixels = int(valid_inside.sum())
            cell_area = abs(float(dataset.res[0]) * float(dataset.res[1]))
            details: dict[str, Any] = {
                "aoi_pixels": total_pixels,
                "valid_pixels": valid_pixels,
                "valid_area_m2": valid_pixels * cell_area,
                "valid_fraction_of_aoi_pixels": valid_pixels / total_pixels if total_pixels else 0.0,
            }
            if valid_pixels:
                sample = values[valid_inside]
                details["depth_or_elevation_m"] = {
                    "min": float(sample.min()),
                    "max": float(sample.max()),
                    "mean": float(sample.mean()),
                }
                if uncertainty is not None:
                    uncertainty_sample = uncertainty[valid_inside]
                    details["uncertainty_m"] = {
                        "min": float(uncertainty_sample.min()),
                        "max": float(uncertainty_sample.max()),
                        "mean": float(uncertainty_sample.mean()),
                    }
            record["aoi"][name] = details
        return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    terrain_root = args.repo_root / "research/coastal-terrain-and-flood-modeling/processed/aoi"
    primary, _ = load_aoi(terrain_root / "saco-pilot-01-primary-aoi.geojson")
    domain, _ = load_aoi(terrain_root / "saco-pilot-01-computational-domain.geojson")
    aois = {"primary_aoi": primary, "computational_domain": domain}

    primary_area = float(primary.area)
    domain_area = float(domain.area)
    raw_root = args.evidence_root / "raw"
    w00449 = qualify_raster(raw_root / "W00449_MB_1m_MLLW_1of1.bag", aois)
    h12726 = qualify_raster(raw_root / "H12726_MB_4m_MLLW_combined.bag", aois)

    output = {
        "schema_version": 1,
        "assignment_id": "SCI-001",
        "computed_at_utc": "2026-12-12T13:18:00Z",
        "study_crs": "EPSG:26919",
        "vertical_reference_policy": "Native MLLW depth is retained. No MLLW-to-NAVD88 conversion is performed.",
        "aoi_area_m2": primary_area,
        "computational_domain_area_m2": domain_area,
        "sources": [w00449, h12726],
        "coverage_summary": {
            "W00449_primary_fraction_of_aoi": w00449["aoi"]["primary_aoi"]["valid_area_m2"] / primary_area,
            "W00449_domain_fraction": w00449["aoi"]["computational_domain"]["valid_area_m2"] / domain_area,
            "H12726_primary_fraction_of_aoi": h12726["aoi"]["primary_aoi"]["valid_area_m2"] / primary_area,
            "H12726_domain_fraction": h12726["aoi"]["computational_domain"]["valid_area_m2"] / domain_area,
            "union_domain_fraction_approximate": (
                w00449["aoi"]["computational_domain"]["valid_area_m2"]
                + h12726["aoi"]["computational_domain"]["valid_area_m2"]
            ) / domain_area,
        },
        "qualification": {
            "continuous_local_bathymetry_gate": "not_passed",
            "reason": "W00449 supplies a surveyed 1 m MLLW surface in a limited Saco River/nearshore footprint; H12726 supplies a surveyed 4 m MLLW surface offshore but does not intersect the primary AOI. The two source families do not provide a complete compatible land-to-seabed surface.",
            "uncertainty_treatment": "Use each BAG uncertainty band as source-specific uncertainty; do not assign a single uncertainty to a mosaic.",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
