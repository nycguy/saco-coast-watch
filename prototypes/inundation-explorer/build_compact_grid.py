#!/usr/bin/env python3
"""Build a small browser grid from an acquired OGIS DEM artifact.

The input is intentionally explicit: a locally acquired, 1 m Float32 GeoTIFF
is averaged to 8 m cells for client delivery. This reduces transfer/rendering
cost; it does not create finer measured accuracy. A separate rasterized public
waterbody layer supplies permanent-water exclusion for the acquired overlap.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np


def gdal_json(path):
    output = subprocess.check_output(["gdalinfo", "-json", str(path)], text=True)
    return json.loads(output)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dem", type=Path, required=True)
    parser.add_argument("--water-mask", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artifact-id", required=True)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--dem-sha256", required=True)
    args = parser.parse_args()

    info = gdal_json(args.dem)
    mask_info = gdal_json(args.water_mask)
    width, height = info["size"]
    mask_width, mask_height = mask_info["size"]
    if (width, height) != (mask_width, mask_height):
        raise SystemExit("DEM and water mask dimensions do not match")
    band = info["bands"][0]
    nodata = float(band.get("noDataValue", -9999))
    dem_bin = args.dem.with_suffix("")
    mask_bin = args.water_mask.with_suffix("")
    subprocess.run(["gdal_translate", "-q", "-of", "ENVI", "-ot", "Float32", str(args.dem), str(dem_bin)], check=True)
    subprocess.run(["gdal_translate", "-q", "-of", "ENVI", "-ot", "Byte", str(args.water_mask), str(mask_bin)], check=True)
    elevations = np.fromfile(dem_bin, dtype="<f4", count=width * height).reshape((height, width))
    water = np.fromfile(mask_bin, dtype="u1", count=width * height).reshape((height, width)) > 0
    valid = np.isfinite(elevations) & (elevations != nodata)
    elevations_cm = np.where(valid, np.rint(elevations * 100).astype(np.int32), -32768)
    upper_left_x, pixel_x, _, upper_left_y, _, pixel_y = info["geoTransform"]
    lower_right_x = upper_left_x + width * pixel_x
    lower_right_y = upper_left_y + height * pixel_y
    bbox = info["wgs84Extent"]["coordinates"][0]
    lons = [point[0] for point in bbox]
    lats = [point[1] for point in bbox]
    grid = {
        "schema_version": 1,
        "status": "acquired_ogis_2025_mosaic_processed_partial_overlap",
        "source": {
            "name": "Maine OGIS statewide ImageServer artifact recovered from existing PR #32 run",
            "artifact_id": args.artifact_id,
            "artifact_sha256": args.artifact_sha256,
            "dem_sha256": args.dem_sha256,
            "source_collection": "2025 Maine seamless 1 m 3DEP mosaic",
            "source_url": "https://gis.maine.gov/image/rest/services/DEM/Maine_Elevation_DEM_Statewide/ImageServer",
            "acquisition_method": "existing GitHub artifact reused; no new Actions run",
        },
        "coverage": {
            "bbox_wgs84": [min(lons), min(lats), max(lons), max(lats)],
            "bbox_utm19n": [upper_left_x, lower_right_y, lower_right_x, upper_left_y],
            "study_area_coverage": "partial; southern/western portions of the expanded study bbox are outside this recovered artifact",
        },
        "crs": "EPSG:26919",
        "vertical_datum": "NAVD88",
        "vertical_units": "metres",
        "source_resolution_m": 1,
        "grid_resolution_m": abs(pixel_x),
        "width": width,
        "height": height,
        "bbox_wgs84": [min(lons), min(lats), max(lons), max(lats)],
        "nodata_cm": -32768,
        "elevations_cm": elevations_cm.reshape(-1).tolist(),
        "permanent_water_mask": water.reshape(-1).tolist(),
        "water_mask_source": {
            "name": "USGS 3D Hydrography Program waterbody polygons",
            "sha256": sha256(args.water_mask),
            "ocean_connectivity_required": False,
            "status": "public_waterbody_mask_rasterized_for_overlap; independent permanent-water QA remains open",
        },
        "statistics": {
            "valid_cells": int(valid.sum()),
            "water_cells": int(water.sum()),
            "land_cells": int((valid & ~water).sum()),
            "min_m": float(elevations[valid].min()),
            "max_m": float(elevations[valid].max()),
            "mean_m": float(elevations[valid].mean()),
            "stddev_m": float(elevations[valid].std()),
        },
        "scientific_limitations": [
            "8 m client grid is an average of a 1 m DEM and is a rendering representation, not a finer survey.",
            "This artifact does not cover the entire expanded Ferry Beach/Camp Ellis study bbox.",
            "The recovered OGIS mosaic lineage, acquisition vintage and accuracy remain less specific than the source-qualified NOAA/USGS candidates.",
        ],
    }
    args.output.write_text(json.dumps(grid, separators=(",", ":")) + "\n")
    print(json.dumps({"output": str(args.output), "width": width, "height": height, "valid_cells": int(valid.sum()), "water_cells": int(water.sum())}, indent=2))


if __name__ == "__main__":
    main()
