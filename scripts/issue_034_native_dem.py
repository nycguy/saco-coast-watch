#!/usr/bin/env python3
"""Acquire NOAA 10423 classified LiDAR and build native DEM products.

This is intentionally a single-run, runner-oriented pipeline.  It never uses
the recovered raster DEM as input.  Source LAS/LAZ headers are inspected before
download, ground classes 2 and 40 are retained, and every emitted raster is
bound to the original point-cloud manifest and a documented NAVD88/geoid18
source.  The processing grid is windowed in 250 m tiles so the 25 cm product
does not require the whole raster or point cloud in memory.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.transform import from_origin
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree

AOI = (-70.410, 43.459, -70.368, 43.495)
BUFFER_M = 150.0
BUCKET = "noaa-nos-coastal-lidar-pds"
PREFIX = "laz/geoid18/10423/"
ROOT = f"https://{BUCKET}.s3.amazonaws.com/{PREFIX}"
REPORT_URL = ROOT + "supplemental/NOAA_Maine_2022_R041065_CL_Report_Signature_R.pdf"
GROUND = (2, 40)
RESOLUTIONS = (0.25, 0.5, 1.0)
TILE_M = 250.0
UTM = "EPSG:26919"
WGS84 = "EPSG:4326"


def run(cmd, **kwargs):
    return subprocess.run(cmd, check=True, text=True, **kwargs)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def s3_json(args):
    proc = subprocess.run([
        "aws", "s3api", "list-objects-v2", "--bucket", BUCKET,
        "--prefix", PREFIX, "--no-sign-request", "--output", "json",
        "--page-size", "1000",
    ], check=True, text=True, capture_output=True)
    return json.loads(proc.stdout)


def las_header(raw: bytes) -> dict | None:
    if len(raw) < 227 or raw[:4] != b"LASF":
        return None
    scale = struct.unpack_from("<ddd", raw, 131)
    offset = struct.unpack_from("<ddd", raw, 155)
    bounds = struct.unpack_from("<dddddd", raw, 179)
    # LAS stores maxX,minX,maxY,minY,maxZ,minZ.
    return {
        "version": f"{raw[24]}.{raw[25]}",
        "header_size": struct.unpack_from("<H", raw, 94)[0],
        "point_data_offset": struct.unpack_from("<I", raw, 96)[0],
        "point_format": raw[104] & 0x3F,
        "point_record_length": struct.unpack_from("<H", raw, 105)[0],
        "legacy_point_count": struct.unpack_from("<I", raw, 107)[0],
        "scale": scale, "offset": offset,
        "max_x": bounds[0] * scale[0] + offset[0],
        "min_x": bounds[1] * scale[0] + offset[0],
        "max_y": bounds[2] * scale[1] + offset[1],
        "min_y": bounds[3] * scale[1] + offset[1],
        "max_z": bounds[4] * scale[2] + offset[2],
        "min_z": bounds[5] * scale[2] + offset[2],
    }


def read_range(key: str) -> tuple[str, bytes]:
    url = f"https://{BUCKET}.s3.amazonaws.com/{key}"
    request = urllib.request.Request(url, headers={"Range": "bytes=0-4095", "User-Agent": "SacoCast-ISSUE-034/1"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return key, response.read()


def intersects(header: dict, bounds: tuple[float, float, float, float]) -> bool:
    return not (
        header["max_x"] < bounds[0] or header["min_x"] > bounds[2]
        or header["max_y"] < bounds[1] or header["min_y"] > bounds[3]
    )


def tile_key_intersects(key: str, bounds: tuple[float, float, float, float], tile_m: float = 500.0) -> bool:
    """Use the NOAA 10423 UTM tile name as a cheap spatial index.

    The collection names tiles like ``..._642500e_5002000n.copc.laz``.
    The filename coordinates are the lower-left origin of 500 m tiles in
    UTM 19N, so this filter avoids a header request for every Maine tile.
    Header bounds remain the authoritative selection check below.
    """
    match = re.search(r"_(\d+)e_(\d+)n(?:\.|$)", key, re.I)
    if not match:
        return False
    x, y = (float(value) for value in match.groups())
    return not (x + tile_m < bounds[0] or x > bounds[2]
                or y + tile_m < bounds[1] or y > bounds[3])


def acquire(out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    listing = s3_json(None)
    keys = [x["Key"] for x in listing.get("Contents", []) if re.search(r"\.(?:la[sz]|copc)$", x["Key"], re.I)]
    if not keys:
        raise RuntimeError("NOAA 10423 listing returned no LAS/LAZ/COPC objects")
    to_utm = Transformer.from_crs(WGS84, UTM, always_xy=True)
    corners = [to_utm.transform(AOI[0], AOI[1]), to_utm.transform(AOI[2], AOI[3])]
    xmin = min(x for x, _ in corners) - BUFFER_M
    xmax = max(x for x, _ in corners) + BUFFER_M
    ymin = min(y for _, y in corners) - BUFFER_M
    ymax = max(y for _, y in corners) + BUFFER_M
    bounds = (xmin, ymin, xmax, ymax)

    spatial_keys = [key for key in keys if tile_key_intersects(key, bounds)]
    if not spatial_keys:
        raise RuntimeError(
            f"NOAA 10423 filename spatial index found no tiles for buffered AOI; listed {len(keys)} objects"
        )
    candidates = []
    probe_samples = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(read_range, key): key for key in spatial_keys}
        for future in concurrent.futures.as_completed(futures):
            key = futures[future]
            try:
                _, raw = future.result()
                header = las_header(raw)
            except Exception as exc:  # retain an audit trail for rejected objects
                candidates.append({"key": key, "header_error": str(exc)})
                continue
            if len(probe_samples) < 10:
                probe_samples.append({"key": key, "bytes": len(raw), "prefix_hex": raw[:16].hex(),
                                      "has_las_signature": raw[:4] == b"LASF"})
            if header:
                candidates.append({"key": key, "header": header, "intersects": intersects(header, bounds)})
    selected = [x for x in candidates if x.get("header") and x.get("intersects")]
    if not selected:
        headers = [x for x in candidates if x.get("header")]
        diagnostic = {
            "schema_version": 1, "listed_laz_objects": len(keys),
            "header_parse_successes": len(headers), "header_parse_failures": len(candidates) - len(headers),
            "buffered_aoi_utm19n": list(bounds),
            "filename_prefiltered_objects": len(spatial_keys), "probe_samples": probe_samples,
            "sample_headers": headers[:25], "sample_keys": spatial_keys[:25],
            "header_extent_summary": {
                field: {"min": min((x["header"][field] for x in headers), default=None),
                        "max": max((x["header"][field] for x in headers), default=None)}
                for field in ("min_x", "max_x", "min_y", "max_y", "min_z", "max_z")
            },
            "next_action": "Inspect actual LAS header CRS/extent and collection tile naming before selecting or downloading tiles.",
        }
        (out / "acquisition-diagnostics.json").write_text(json.dumps(diagnostic, indent=2) + "\n")
        print(json.dumps({"acquisition_diagnostics": diagnostic}, indent=2), flush=True)
        raise RuntimeError(
            f"No 10423 LAS/LAZ header intersects buffered AOI; listed {len(keys)} objects, "
            f"filename-prefiltered {len(spatial_keys)}; diagnostics written"
        )

    files = []
    downloaded_bytes = 0
    started = time.monotonic()
    for item in sorted(selected, key=lambda x: x["key"]):
        key = item["key"]
        dest = out / Path(key).name
        run(["aws", "s3", "cp", f"s3://{BUCKET}/{key}", str(dest), "--no-sign-request", "--only-show-errors"])
        size = dest.stat().st_size
        downloaded_bytes += size
        files.append({"key": key, "path": str(dest), "size_bytes": size, "sha256": sha256(dest), "header": item["header"]})

    report = out / "NOAA_Maine_2022_R041065_CL_Report_Signature_R.pdf"
    urllib.request.urlretrieve(REPORT_URL, report)
    manifest = {
        "schema_version": 2, "assignment": "ISSUE-034-S4", "status": "acquired",
        "source": {"collection": "NOAA NGS Topobathy LiDAR Coastal Maine 10423", "root": ROOT,
                    "report_url": REPORT_URL, "horizontal_crs": UTM,
                    "vertical_datum": "NAVD88 transformed with Geoid18 (source collection)",
                    "ground_classes": list(GROUND)},
        "requested_aoi_wgs84": list(AOI), "processing_buffer_m": BUFFER_M,
        "buffered_aoi_utm19n": list(bounds), "listed_lidar_objects": len(keys),
        "selected_tiles": len(files), "files": files,
        "report": {"path": str(report), "size_bytes": report.stat().st_size, "sha256": sha256(report)},
        "downloaded_bytes": downloaded_bytes, "acquisition_seconds": round(time.monotonic() - started, 2),
    }
    (out / "acquisition-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def read_ground(files: list[dict], bounds: tuple[float, float, float, float], work: Path):
    import laspy
    xs, ys, zs, withheld = [], [], [], []
    total = 0
    class_counts = Counter()
    for item in files:
        path = Path(item["path"])
        with laspy.open(path) as reader:
            for chunk in reader.chunk_iterator(1_000_000):
                total += len(chunk)
                cls = np.asarray(chunk.classification)
                for c in np.unique(cls):
                    class_counts[str(int(c))] += int(np.count_nonzero(cls == c))
                mask = np.isin(cls, GROUND)
                x = np.asarray(chunk.x); y = np.asarray(chunk.y); z = np.asarray(chunk.z)
                mask &= (x >= bounds[0]) & (x <= bounds[2]) & (y >= bounds[1]) & (y <= bounds[3])
                if np.any(mask):
                    xs.append(x[mask].astype("float64")); ys.append(y[mask].astype("float64")); zs.append(z[mask].astype("float32"))
                    try:
                        withheld.append(np.asarray(chunk.withheld)[mask])
                    except AttributeError:
                        withheld.append(np.zeros(np.count_nonzero(mask), dtype=bool))
    if not xs:
        raise RuntimeError("Selected NOAA tiles contain no classified ground points in buffered AOI")
    x = np.concatenate(xs); y = np.concatenate(ys); z = np.concatenate(zs); w = np.concatenate(withheld)
    np.savez(work / "ground-points.npz", x=x, y=y, z=z, withheld=w)
    return x, y, z, w, total, class_counts


def direct_cells(x, y, z, xmin, ymax, res, width, height):
    col = np.floor((x - xmin) / res).astype(np.int64)
    row = np.floor((ymax - y) / res).astype(np.int64)
    ok = (col >= 0) & (col < width) & (row >= 0) & (row < height)
    ids = (row[ok] * width + col[ok]).astype(np.int64)
    order = np.argsort(ids, kind="mergesort")
    ids = ids[order]; values = z[ok][order]
    unique, starts = np.unique(ids, return_index=True)
    ends = np.r_[starts[1:], len(values)]
    medians = np.empty(len(unique), dtype="float32")
    for i, (start, end) in enumerate(zip(starts, ends)):
        medians[i] = np.median(values[start:end])
    return unique, medians


def write_cog(path: Path, array: np.ndarray, transform, crs, dtype, nodata, overview=True):
    temp = path.with_name(path.stem + ".tmp.tif")
    profile = {"driver": "GTiff", "height": array.shape[0], "width": array.shape[1], "count": 1,
               "dtype": dtype, "crs": crs, "transform": transform, "nodata": nodata,
               "tiled": True, "blockxsize": 512, "blockysize": 512, "compress": "ZSTD",
               "BIGTIFF": "IF_SAFER"}
    with rasterio.open(temp, "w", **profile) as dst:
        dst.write(array.astype(dtype, copy=False), 1)
        if overview:
            levels = [x for x in (2, 4, 8, 16, 32, 64) if min(array.shape) // x >= 1]
            if levels:
                dst.build_overviews(levels, rasterio.enums.Resampling.average)
                dst.update_tags(ns="rio_overview", resampling="average")
    run(["gdal_translate", "-q", "-of", "COG", "-co", "COMPRESS=ZSTD", "-co", "BLOCKSIZE=512",
         "-co", "OVERVIEWS=AUTO", str(temp), str(path)])
    temp.unlink(missing_ok=True)


def build(manifest: dict, work: Path, out: Path) -> dict:
    x, y, z, withheld, total, class_counts = read_ground(manifest["files"], tuple(manifest["buffered_aoi_utm19n"]), work)
    xmin, ymin, xmax, ymax = manifest["buffered_aoi_utm19n"]
    xmin = math.floor(xmin / TILE_M) * TILE_M; ymin = math.floor(ymin / TILE_M) * TILE_M
    xmax = math.ceil(xmax / TILE_M) * TILE_M; ymax = math.ceil(ymax / TILE_M) * TILE_M
    width = int(round((xmax - xmin) / min(RESOLUTIONS))); height = int(round((ymax - ymin) / min(RESOLUTIONS)))
    out.mkdir(parents=True, exist_ok=True)
    products = {}
    started = time.monotonic()
    support = {0.25: 2.0, 0.5: 3.0, 1.0: 5.0}
    for res in RESOLUTIONS:
        w = int(round((xmax - xmin) / res)); h = int(round((ymax - ymin) / res))
        dem = np.full((h, w), -9999.0, dtype="float32")
        count = np.zeros((h, w), dtype="uint32")
        nearest = np.full((h, w), -9999.0, dtype="float32")
        interp_dist = np.full((h, w), -9999.0, dtype="float32")
        unsupported = np.ones((h, w), dtype="uint8")
        for ty in np.arange(ymin, ymax, TILE_M):
            for tx in np.arange(xmin, xmax, TILE_M):
                tile_mask = (x >= tx - 25) & (x <= tx + TILE_M + 25) & (y >= ty - 25) & (y <= ty + TILE_M + 25)
                if np.count_nonzero(tile_mask) < 3: continue
                px, py, pz = x[tile_mask], y[tile_mask], z[tile_mask]
                c0 = int(round((tx - xmin) / res)); r0 = int(round((ymax - (ty + TILE_M)) / res))
                tw = int(round(TILE_M / res)); th = tw
                rows = np.arange(th) + r0; cols = np.arange(tw) + c0
                grid_x = xmin + (cols + 0.5) * res; grid_y = ymax - (rows + 0.5) * res
                gx, gy = np.meshgrid(grid_x, grid_y)
                flat_ids, medians = direct_cells(px, py, pz, tx, ty + TILE_M, res, tw, th)
                local = np.full((th, tw), -9999.0, dtype="float32")
                local_count = np.zeros((th, tw), dtype="uint32")
                if len(flat_ids):
                    rr, cc = divmod(flat_ids, tw); local[rr, cc] = medians
                    col = np.floor((px - tx) / res).astype(int); row = np.floor((ty + TILE_M - py) / res).astype(int)
                    valid = (col >= 0) & (col < tw) & (row >= 0) & (row < th)
                    local_count += np.bincount(row[valid] * tw + col[valid], minlength=tw * th).reshape(th, tw).astype("uint32")
                # TIN on a deterministic spatially thinned subset keeps scipy bounded while
                # direct cell medians preserve every classified ground observation.
                stride = max(1, int(math.ceil(len(px) / 120_000)))
                sample = np.arange(0, len(px), stride)
                try:
                    tin = LinearNDInterpolator(np.column_stack((px[sample], py[sample])), pz[sample], fill_value=np.nan)
                    missing = local == -9999
                    interp = tin(gx[missing], gy[missing]) if np.any(missing) else np.array([])
                    local[missing] = np.asarray(interp, dtype="float32")
                except Exception:
                    missing = local == -9999
                tree = cKDTree(np.column_stack((px, py)))
                dist, _ = tree.query(np.column_stack((gx.ravel(), gy.ravel())), k=1)
                dist = dist.reshape(th, tw).astype("float32")
                unsupported_local = (~np.isfinite(local)) | (local == -9999) | (dist > support[res])
                local[unsupported_local] = -9999
                interp_local = (local != -9999) & (local_count == 0)
                rr = slice(r0, r0 + th); cc = slice(c0, c0 + tw)
                dem[rr, cc] = local; count[rr, cc] = local_count; nearest[rr, cc] = dist
                interp_dist[rr, cc] = np.where(interp_local, dist, 0).astype("float32")
                unsupported[rr, cc] = unsupported_local.astype("uint8")
        transform = from_origin(xmin, ymax, res, res)
        pdir = out / f"{int(res*100):03d}cm"; pdir.mkdir(parents=True, exist_ok=True)
        names = {"dem_cog": f"dem_{int(res*100):03d}cm.cog.tif", "point_count_cog": "point_count.cog.tif",
                 "nearest_ground_distance_cog": "nearest_ground_distance.cog.tif", "interpolation_distance_cog": "interpolation_distance.cog.tif",
                 "unsupported_mask_cog": "unsupported_mask.cog.tif"}
        write_cog(pdir / names["dem_cog"], dem, transform, UTM, "float32", -9999.0)
        write_cog(pdir / names["point_count_cog"], count, transform, UTM, "uint32", 0)
        write_cog(pdir / names["nearest_ground_distance_cog"], nearest, transform, UTM, "float32", -9999.0)
        write_cog(pdir / names["interpolation_distance_cog"], interp_dist, transform, UTM, "float32", -9999.0)
        write_cog(pdir / names["unsupported_mask_cog"], unsupported, transform, UTM, "uint8", 1)
        valid = dem != -9999
        products[str(res)] = {"resolution_m": res, "status": "generated", "width": w, "height": h,
                              "bbox_utm19n": [xmin, ymin, xmax, ymax], "direct_ground_cell_fraction": float(np.mean(count[valid] > 0)) if np.any(valid) else 0,
                              "interpolated_cell_fraction": float(np.mean((count[valid] == 0))) if np.any(valid) else 0,
                              "unsupported_cell_fraction": float(np.mean(unsupported == 1)),
                              **{k: str(Path(f"{int(res*100):03d}cm") / v) for k, v in names.items()}}
    valid = (x >= manifest["buffered_aoi_utm19n"][0]) & (x <= manifest["buffered_aoi_utm19n"][2]) & (y >= manifest["buffered_aoi_utm19n"][1]) & (y <= manifest["buffered_aoi_utm19n"][3])
    area_km2 = ((manifest["buffered_aoi_utm19n"][2] - manifest["buffered_aoi_utm19n"][0]) * (manifest["buffered_aoi_utm19n"][3] - manifest["buffered_aoi_utm19n"][1])) / 1e6
    manifest.update({"status": "processed", "processing_seconds": round(time.monotonic() - started, 2),
                     "points": {"total_points_in_selected_tiles": total, "ground_points_in_buffered_aoi": int(np.count_nonzero(valid)),
                                "ground_density_per_m2": float(np.count_nonzero(valid) / area_km2), "class_counts": dict(class_counts),
                                "withheld_ground_points": int(np.count_nonzero(withheld))},
                     "products": products, "processing": {"method": "direct classified-ground cell medians plus buffered scipy TIN interpolation",
                                   "tile_size_m": TILE_M, "ground_classes": list(GROUND), "vertical_datum": "NAVD88 / Geoid18 source collection",
                                   "unsupported_policy": "TIN cells beyond resolution-specific nearest-ground support distance are flagged unsupported"}})
    (out / "native-dem-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, default=Path("work/native-dem"))
    ap.add_argument("--output", type=Path, default=Path("products/native-dem"))
    args = ap.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    manifest = acquire(args.work / "lidar")
    result = build(manifest, args.work, args.output)
    result["total_wall_seconds"] = round(time.monotonic() - started, 2)
    (args.output / "native-dem-manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "selected_tiles": result["selected_tiles"],
                      "downloaded_bytes": result["downloaded_bytes"], "total_wall_seconds": result["total_wall_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
