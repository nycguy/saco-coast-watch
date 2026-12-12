#!/usr/bin/env python3
"""Build a source-preserving native 1 m Saco Pilot 01 terrain collar."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import geometry_mask, rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds
from shapely.geometry import shape


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original"
AOI = ROOT / "processed" / "aoi" / "saco-pilot-01-primary-aoi.geojson"
OUT = ROOT / "processed" / "native"

TARGET_CRS = "EPSG:26919"
COLLAR_M = 750.0
NODATA = -999999.0


def load_primary():
    data = json.loads(AOI.read_text())
    return shape(data["features"][0]["geometry"])


def target_grid():
    bounds = load_primary().buffer(COLLAR_M).bounds
    left = math.floor(bounds[0])
    bottom = math.floor(bounds[1])
    right = math.ceil(bounds[2])
    top = math.ceil(bounds[3])
    width = right - left
    height = top - bottom
    return left, bottom, right, top, width, height, from_origin(left, top, 1.0, 1.0)


def reproject_source(path: Path, transform, width: int, height: int) -> tuple[np.ndarray, np.ndarray, dict]:
    destination = np.full((height, width), NODATA, dtype=np.float32)
    valid = np.zeros((height, width), dtype=np.uint8)
    with rasterio.open(path) as source:
        reproject(
            source=rasterio.band(source, 1),
            destination=destination,
            src_transform=source.transform,
            src_crs=source.crs,
            src_nodata=source.nodata if source.nodata is not None else NODATA,
            dst_transform=transform,
            dst_crs=TARGET_CRS,
            dst_nodata=NODATA,
            resampling=Resampling.nearest,
            init_dest_nodata=True,
        )
        valid = np.where(destination != NODATA, 1, 0).astype(np.uint8)
        metadata = {
            "path": str(path.relative_to(ROOT)),
            "source_crs": str(source.crs),
            "source_nodata": source.nodata,
            "resolution": source.res,
        }
    return destination, valid, metadata


def write_raster(path: Path, array: np.ndarray, transform, dtype: str = "float32", nodata=NODATA) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    profile = {
        "driver": "GTiff",
        "height": array.shape[0],
        "width": array.shape[1],
        "count": 1,
        "dtype": dtype,
        "crs": TARGET_CRS,
        "transform": transform,
        "nodata": nodata,
        "compress": "deflate",
        "predictor": 2 if dtype != "uint8" else 1,
        "tiled": True,
        "blockxsize": 256,
        "blockysize": 256,
    }
    with rasterio.open(path, "w", **profile) as destination:
        destination.write(array.astype(dtype), 1)


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    left, bottom, right, top, width, height, transform = target_grid()
    primary = load_primary()
    primary_mask = geometry_mask([primary], out_shape=(height, width), transform=transform, invert=True)

    usgs_path = ORIGINAL / "maine-dem" / "USGS_1M_SacoBay_2020_A20_crop.tif"
    noaa_paths = sorted((ORIGINAL / "noaa-usace-2014").glob("2022_*_dem.tif"))
    usgs, usgs_valid, usgs_meta = reproject_source(usgs_path, transform, width, height)
    noaa = np.full((height, width), NODATA, dtype=np.float32)
    noaa_valid = np.zeros((height, width), dtype=np.uint8)
    noaa_metadata = []
    for path in noaa_paths:
        candidate, candidate_valid, metadata = reproject_source(path, transform, width, height)
        replace = (noaa_valid == 0) & (candidate_valid == 1)
        noaa[replace] = candidate[replace]
        noaa_valid[replace] = 1
        noaa_metadata.append(metadata)

    # NOAA topobathy takes precedence where it has valid cells. USGS fills
    # remaining gaps. No edge replication or interpolation is permitted.
    terrain = np.where(noaa_valid == 1, noaa, usgs).astype(np.float32)
    valid = ((noaa_valid == 1) | (usgs_valid == 1)) & (terrain != NODATA)
    source_code = np.where(noaa_valid == 1, 2, np.where(usgs_valid == 1, 1, 0)).astype(np.uint8)
    water_candidate = (source_code == 2) & valid & (terrain <= 0.0)
    land_candidate = valid & ~water_candidate
    uncertainty = np.full((height, width), NODATA, dtype=np.float32)
    uncertainty[source_code == 1] = 0.15
    uncertainty[source_code == 2] = 0.298

    write_raster(OUT / "saco-pilot-01-terrain-1m-collar.tif", np.where(valid, terrain, NODATA), transform)
    write_raster(OUT / "saco-pilot-01-source-code-1m-collar.tif", source_code, transform, "uint8", 255)
    write_raster(OUT / "saco-pilot-01-water-candidate-1m-collar.tif", water_candidate.astype(np.uint8), transform, "uint8", 255)
    write_raster(OUT / "saco-pilot-01-land-candidate-1m-collar.tif", land_candidate.astype(np.uint8), transform, "uint8", 255)
    write_raster(OUT / "saco-pilot-01-primary-mask-1m.tif", primary_mask.astype(np.uint8), transform, "uint8", 255)
    write_raster(OUT / "saco-pilot-01-uncertainty-1m-collar.tif", np.where(valid, uncertainty, NODATA), transform)

    metadata = {
        "schema_version": 1,
        "product": "Saco Pilot 01 native 1 m terrain collar",
        "crs": TARGET_CRS,
        "vertical_reference": "NAVD88 / Geoid18 context for USGS 2020 and NOAA 2022-2023 sources",
        "bounds_m": {"left": left, "bottom": bottom, "right": right, "top": top},
        "shape": {"width": width, "height": height, "resolution_m": 1},
        "collar_m": COLLAR_M,
        "source_precedence": {"2": "NOAA 2022-2023 topobathy", "1": "USGS 2020 DEM", "0": "NoData"},
        "source_metadata": {"usgs": usgs_meta, "noaa": noaa_metadata},
        "valid_cells": int(valid.sum()),
        "nodata_cells": int((~valid).sum()),
        "primary_mask_cells": int(primary_mask.sum()),
        "water_candidate_cells": int(water_candidate.sum()),
        "land_candidate_cells": int(land_candidate.sum()),
        "uncertainty_note": "0.15 m and 0.298 m are conservative source-class placeholders for sensitivity testing, not a new survey accuracy claim",
        "water_note": "water candidate is NOAA topobathy <= 0 m NAVD88 and requires audited ocean/river masks before interpretation",
        "no_edge_replication": True,
    }
    (OUT / "saco-pilot-01-terrain-1m-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return metadata


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
