#!/usr/bin/env python3
"""Build bounded, source-preserving low-resolution research terrain products."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "original"
OUT = ROOT / "processed/terrain"
RESOLUTION = 10.0
LEFT, BOTTOM, RIGHT, TOP = 385000.0, 4810000.0, 395000.0, 4820000.0


def read_downsampled(path: Path, left: float, bottom: float, right: float, top: float) -> tuple[np.ndarray, dict]:
    with rasterio.open(path) as source:
        window = rasterio.windows.from_bounds(left, bottom, right, top, source.transform)
        window = window.round_offsets().round_lengths()
        width = max(1, int(round((right - left) / RESOLUTION)))
        height = max(1, int(round((top - bottom) / RESOLUTION)))
        data = source.read(
            1,
            window=window,
            out_shape=(height, width),
            resampling=Resampling.average,
            masked=True,
        )
        transform = from_origin(left, top, RESOLUTION, RESOLUTION)
        return np.asarray(data.filled(np.nan), dtype=np.float32), {
            "crs": source.crs,
            "transform": transform,
            "nodata": np.nan,
            "source": str(path.relative_to(ROOT)),
        }


def read_mosaic(paths: list[Path]) -> tuple[np.ndarray, dict]:
    """Read 1 m source tiles directly into the 10 m study grid."""
    width = int(round((RIGHT - LEFT) / RESOLUTION))
    height = int(round((TOP - BOTTOM) / RESOLUTION))
    mosaic = np.full((height, width), np.nan, dtype=np.float32)
    for path in paths:
        with rasterio.open(path) as source:
            bounds = source.bounds
            overlap_left = max(LEFT, bounds.left)
            overlap_right = min(RIGHT, bounds.right)
            overlap_bottom = max(BOTTOM, bounds.bottom)
            overlap_top = min(TOP, bounds.top)
            if overlap_left >= overlap_right or overlap_bottom >= overlap_top:
                continue
            window = rasterio.windows.from_bounds(
                overlap_left, overlap_bottom, overlap_right, overlap_top, source.transform
            ).round_offsets().round_lengths()
            target_left = int(round((overlap_left - LEFT) / RESOLUTION))
            target_top = int(round((TOP - overlap_top) / RESOLUTION))
            target_width = int(round(window.width / RESOLUTION))
            target_height = int(round(window.height / RESOLUTION))
            if target_width <= 0 or target_height <= 0:
                continue
            data = source.read(
                1,
                window=window,
                out_shape=(target_height, target_width),
                resampling=Resampling.average,
                masked=True,
            )
            values = np.asarray(data.filled(np.nan), dtype=np.float32)
            end_row = min(height, target_top + values.shape[0])
            end_col = min(width, target_left + values.shape[1])
            target = mosaic[target_top:end_row, target_left:end_col]
            incoming = values[: target.shape[0], : target.shape[1]]
            # Later source tiles never silently overwrite an already populated
            # value. Provenance is kept in the source-code raster below.
            target[np.isnan(target) & np.isfinite(incoming)] = incoming[np.isnan(target) & np.isfinite(incoming)]
    return mosaic, {"crs": rasterio.crs.CRS.from_epsg(6348), "transform": from_origin(LEFT, TOP, RESOLUTION, RESOLUTION)}


def write(path: Path, array: np.ndarray, profile: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    profile = {
        "driver": "GTiff",
        "height": array.shape[0],
        "width": array.shape[1],
        "count": 1,
        "dtype": "float32" if array.dtype.kind == "f" else "uint8",
        "crs": profile["crs"],
        "transform": profile["transform"],
        "nodata": -999999.0 if array.dtype.kind == "f" else 0,
        "compress": "deflate",
        "predictor": 3 if array.dtype.kind == "f" else 2,
        "tiled": True,
        "blockxsize": 256,
        "blockysize": 256,
    }
    values = np.where(np.isfinite(array), array, profile["nodata"]).astype(profile["dtype"])
    with rasterio.open(path, "w", **profile) as destination:
        destination.write(values, 1)


def run() -> dict[str, object]:
    OUT.mkdir(parents=True, exist_ok=True)
    land_path = RAW / "maine-dem/USGS_1M_SacoBay_2020_A20_crop.tif"
    topobathy_paths = sorted((RAW / "noaa-usace-2014").glob("2022_*_dem.tif"))
    land, land_profile = read_downsampled(land_path, LEFT, BOTTOM, RIGHT, TOP)
    topo, topo_profile = read_mosaic(topobathy_paths)
    combined = topo.copy()
    use_land = ~np.isfinite(combined) & np.isfinite(land)
    combined[use_land] = land[use_land]
    source_code = np.zeros(combined.shape, dtype=np.uint8)
    source_code[np.isfinite(land)] = 1
    source_code[np.isfinite(topo)] = 2
    write(OUT / "terrain_10m_unconditioned.tif", combined, topo_profile)
    write(OUT / "terrain_source_10m.tif", source_code, topo_profile)

    # A separate, explicitly documented hydrologic surface is intentionally
    # conservative: it is only a 10 m research conditioning fixture, not a
    # production terrain. It does not fill pits or bridge barriers.
    conditioned = combined.copy()
    write(OUT / "terrain_10m_connectivity_surface.tif", conditioned, topo_profile)
    metadata = {
        "schema_version": 1,
        "extent_epsg6348": {"left": LEFT, "bottom": BOTTOM, "right": RIGHT, "top": TOP},
        "resolution_m": RESOLUTION,
        "vertical_reference": "NAVD88 / Geoid18 for 2020 USGS and NOAA 2022 source surfaces; verify tile metadata before datum mixing",
        "source_code": {"0": "NoData", "1": "USGS South Coastal Maine 2020 land DEM", "2": "NOAA NGS Coastal Maine 2022-2023 topobathy DEM"},
        "conditioning": "none; connectivity surface currently preserves the unconditioned surface",
        "non_claims": ["not a seamless validated land-to-water surface", "not a dynamic hydraulic model", "not a flood forecast"],
        "outputs": [
            "processed/terrain/terrain_10m_unconditioned.tif",
            "processed/terrain/terrain_10m_connectivity_surface.tif",
            "processed/terrain/terrain_source_10m.tif",
        ],
    }
    (OUT / "terrain_10m_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
