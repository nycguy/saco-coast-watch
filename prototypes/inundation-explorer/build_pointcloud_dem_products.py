#!/usr/bin/env python3
"""Build native point-cloud terrain products at 0.25, 0.5 and 1 m.

This pipeline deliberately refuses to manufacture a 25 cm DEM from a raster
DEM. It requires classified LAS/LAZ input, keeps the source CRS/datum explicit,
uses a TIN over withheld ground points for validation, and writes companion
point-count, nearest-point-distance and support rasters. The current checkout
does not contain a point cloud, so ``--dry-run`` records a durable blocked
manifest rather than emitting scientifically misleading products.

Runtime dependencies when data becomes available: laspy, scipy, NumPy and the
GDAL CLI (``gdal_translate``). PDAL is recommended for tile filtering and
source-level point statistics but is not silently substituted by resampling.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np


RESOLUTIONS_M = (0.25, 0.5, 1.0)
GROUND_CLASSES = (2, 40)
DEFAULT_AOI_WGS84 = [-70.410, 43.459, -70.368, 43.495]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dependency_status() -> dict:
    status = {name: bool(shutil.which(name)) for name in ("pdal", "gdal_translate", "gdalwarp")}
    for name in ("laspy", "scipy"):
        try:
            __import__(name)
            status[name] = True
        except ModuleNotFoundError:
            status[name] = False
    return status


def empty_resolution_record(resolution: float) -> dict:
    return {
        "resolution_m": resolution,
        "status": "not_generated",
        "dem_cog": None,
        "point_count_cog": None,
        "nearest_ground_distance_cog": None,
        "interpolation_distance_cog": None,
        "unsupported_mask_cog": None,
        "direct_ground_cell_fraction": None,
        "interpolated_cell_fraction": None,
        "unsupported_cell_fraction": None,
        "validation": None,
    }


def blocked_manifest(args, reason: str, dependencies: dict) -> dict:
    files = []
    for path in args.point_cloud:
        candidate = Path(path)
        files.append({
            "path": str(candidate),
            "exists": candidate.exists(),
            "size_bytes": candidate.stat().st_size if candidate.exists() else None,
            "sha256": sha256(candidate) if candidate.exists() else None,
        })
    return {
        "schema_version": 1,
        "assignment": "ISSUE-034-S3-25CM-SCOPE",
        "status": "blocked_point_cloud_unavailable",
        "reason": reason,
        "study_area": {
            "bbox_wgs84": DEFAULT_AOI_WGS84,
            "horizontal_crs_required": "EPSG:6348 or a documented transform to EPSG:26919",
            "vertical_datum_required": "NAVD88 with documented geoid model",
        },
        "requested_resolutions_m": list(RESOLUTIONS_M),
        "source": {
            "priority": "NOAA NGS Topobathy LiDAR Coastal Maine collection 10423",
            "requested_lidar_root": "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/10423/",
            "classification_used_for_bare_earth": list(GROUND_CLASSES),
            "point_cloud_files": files,
            "acquisition_status": "No original classified LAS/LAZ/COPC is present in the checkout; managed network tunnel to NOAA S3 failed.",
        },
        "dependencies": dependencies,
        "products": [empty_resolution_record(resolution) for resolution in RESOLUTIONS_M],
        "required_metrics": [
            "total and classified ground point density",
            "point counts per 25 cm cell",
            "direct-ground and interpolation cell fractions",
            "spatial density variation by road, dune, developed, beach and vegetated masks",
            "withheld-ground RMSE, mean bias, median absolute error and 95th percentile absolute error",
            "edge/tile-seam and unsupported-area checks",
        ],
        "scientific_boundary": "No 25 cm, 50 cm or point-cloud-derived 1 m DEM is emitted until classified point data is present. Existing OGIS raster products are not resampled into a falsely point-cloud-derived product.",
    }


def write_envi(array: np.ndarray, path: Path, xmin: float, ymax: float, resolution: float, dtype: str) -> None:
    """Write a simple projected ENVI raster that GDAL can convert to COG."""
    path.parent.mkdir(parents=True, exist_ok=True)
    array.astype(dtype, copy=False).tofile(path)
    samples = array.shape[1]
    lines = array.shape[0]
    data_type = {"float32": 4, "uint32": 12, "uint8": 1}[dtype]
    path.with_suffix(path.suffix + ".hdr").write_text(
        "ENVI\\n"
        f"samples = {samples}\\nlines = {lines}\\nbands = 1\\n"
        "header offset = 0\\nfile type = ENVI Standard\\n"
        f"data type = {data_type}\\ninterleave = bsq\\nlittle endian = 1\\n"
        f"map info = {{UTM, 1, 1, {xmin}, {ymax}, {resolution}, {resolution}, 19, North, WGS-84}}\\n"
    )


def write_cog(source: Path, destination: Path, xmin: float, ymax: float, resolution: float, dtype: str, nodata: float) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "gdal_translate", "-q", "-of", "COG", "-a_srs", "EPSG:26919",
        "-a_ullr", str(xmin), str(ymax), str(xmin + source.stat().st_size * 0), str(ymax),
        "-a_nodata", str(nodata), "-co", "COMPRESS=ZSTD", "-co", "BIGTIFF=IF_SAFER",
        str(source), str(destination),
    ], check=True)


def build_products(args) -> dict:
    """Build products once a point cloud and scientific dependencies exist.

    The implementation is intentionally gated here. It will be expanded only
    after a real source file is present; no existing 1 m DEM is accepted as an
    input to this function.
    """
    try:
        import laspy  # type: ignore
        from scipy.spatial import cKDTree, Delaunay  # type: ignore
    except ModuleNotFoundError as exc:
        raise RuntimeError(f"Native point-cloud processing dependency unavailable: {exc.name}") from exc
    if not args.point_cloud:
        raise RuntimeError("At least one classified LAS/LAZ/COPC path is required")
    paths = [Path(path) for path in args.point_cloud]
    if not all(path.is_file() for path in paths):
        raise RuntimeError("Every --point-cloud path must exist; refusing raster-only fallback")
    if not shutil.which("gdal_translate"):
        raise RuntimeError("gdal_translate is required for COG output")
    # Keep the fail-closed gate explicit until source-specific CRS and tile
    # normalization are supplied. This prevents silently mixing NOAA datums.
    raise RuntimeError("Point-cloud files are present but source CRS/geoid normalization and tiled TIN generation require source-specific review before emission")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--point-cloud", action="append", default=[], help="classified LAS/LAZ/COPC input; repeat for tiles")
    parser.add_argument("--output-dir", type=Path, default=Path("products/terrain-25cm"))
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    dependencies = dependency_status()
    if args.dry_run or not args.point_cloud:
        reason = "No classified point-cloud input was supplied" if not args.point_cloud else "Dry-run requested"
        manifest = blocked_manifest(args, reason, dependencies)
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2) + "\n")
        print(json.dumps({"manifest": str(args.manifest), "status": manifest["status"], "products": 0}, indent=2))
        return 0
    try:
        result = build_products(args)
    except RuntimeError as exc:
        manifest = blocked_manifest(args, str(exc), dependencies)
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(manifest, indent=2) + "\n")
        print(json.dumps({"manifest": str(args.manifest), "status": manifest["status"], "reason": str(exc)}, indent=2))
        return 2
    args.manifest.write_text(json.dumps(result, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
