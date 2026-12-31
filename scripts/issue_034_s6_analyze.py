#!/usr/bin/env python3
"""Recover ISSUE-034 products and produce developed-area evidence.

This script consumes the already-generated native DEM artifact.  It never
acquires NOAA point clouds and never changes the source DEM.  Road metrics are
terrain-derived proxies from the 25 cm DEM and are explicitly not pavement or
drainage survey measurements.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import statistics
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import rowcol
from rasterio.windows import from_bounds
from shapely.geometry import LineString, Point, box, mapping, shape

MICROSOFT_URL = "https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Maine.geojson.zip"
UTM = "EPSG:26919"
WGS84 = "EPSG:4326"
FT_PER_M = 3.280839895013123
IN_PER_M = 39.37007874015748


def pct(value):
    return None if value is None else round(float(value) * 100, 4)


def metric(value):
    if value is None:
        return None
    return {"m": round(float(value), 6), "cm": round(float(value) * 100, 3),
            "ft": round(float(value) * FT_PER_M, 4), "in": round(float(value) * IN_PER_M, 3)}


def load_json(path):
    return json.loads(Path(path).read_text())


def normalize_qa(products: Path, output: Path):
    qa = load_json(products / "developed-area-qa.json")
    manifest = load_json(products / "native-dem-manifest.json")
    categories = {}
    for name, value in qa.get("categories", {}).items():
        item = dict(value)
        for key in ("direct_cell_occupancy", "valid_dem_area_fraction", "unsupported_area_fraction"):
            if key in item:
                item[key + "_percent"] = pct(item[key])
        for key in ("interpolation_distance_median", "interpolation_distance_p95", "point_spacing_median", "point_spacing_p95"):
            if key in item:
                item[key + "_cm"] = None if item[key] is None else round(float(item[key]) * 100, 3)
                item[key + "_in"] = None if item[key] is None else round(float(item[key]) * IN_PER_M, 3)
        for key in ("bias_m", "rmse_m", "median_abs_error_m", "p95_abs_error_m"):
            if key in item:
                item[key.replace("_m", "_cm")] = None if item[key] is None else round(float(item[key]) * 100, 3)
                item[key.replace("_m", "_in")] = None if item[key] is None else round(float(item[key]) * IN_PER_M, 3)
        categories[name] = item
    report = {
        "schema_version": 2,
        "assignment": "ISSUE-034-S6",
        "source": {
            "artifact_workflow_run": 52988002060,
            "artifact_id": 18341739176,
            "artifact_zip_sha256": "05f384ba3054b8568c74195a6ae19a675cfdba3d94f6288d42a46e08329a42f0",
            "dem_resolution_m": 0.25,
            "vertical_datum": "NAVD88 / Geoid18 source collection",
            "classified_ground_classes": [2, 40],
            "native_dem_manifest": manifest,
        },
        "qa_source": "Recovered developed-area-qa.json from the existing S5 run; percentages and imperial error units are derived here without changing the source rasters.",
        "categories": categories,
        "validation_provenance": {
            "withheld_point_validation": "Only categories with validation_status=withheld_ground_points contain withheld-point error statistics. No withheld-point result is relabeled independent validation.",
            "independent_validation": "Not present in the recovered native artifact; independent source/checkpoint review remains separate.",
            "internal_consistency": "Cell occupancy, interpolation distance, unsupported masks and raster sampling are internal consistency/support measures, not independent vertical accuracy.",
        },
        "finer_resolution": qa.get("fine_resolution_evaluation", {}),
        "feature_limits": qa.get("feature_limits", {}),
    }
    (output / "terrain-quality-report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def sample(src, xs, ys):
    values = np.array([v[0] for v in src.sample(list(zip(xs, ys)))], dtype="float64")
    nodata = src.nodata if src.nodata is not None else -9999
    values[(values == nodata) | ~np.isfinite(values)] = np.nan
    return values


def line_points(line: LineString, spacing=1.0):
    n = max(2, int(math.ceil(line.length / spacing)) + 1)
    distances = np.linspace(0.0, line.length, n)
    points = [line.interpolate(float(d)) for d in distances]
    return distances, points


def cross_section(line: LineString, distance: float, src, half_width=8.0, step=0.5):
    p = line.interpolate(float(distance))
    eps = min(max(0.5, line.length / 1000), max(0.5, line.length / 10))
    a = line.interpolate(max(0.0, distance - eps))
    b = line.interpolate(min(line.length, distance + eps))
    dx, dy = b.x - a.x, b.y - a.y
    norm = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / norm, dx / norm
    offsets = np.arange(-half_width, half_width + step / 2, step)
    xs = np.array([p.x + nx * o for o in offsets])
    ys = np.array([p.y + ny * o for o in offsets])
    z = sample(src, xs, ys)
    valid = np.isfinite(z)
    central = valid & (np.abs(offsets) <= 3.0)
    side = valid & (np.abs(offsets) >= 3.0) & (np.abs(offsets) <= 7.0)
    def q(mask, quant):
        return float(np.nanpercentile(z[mask], quant)) if np.any(mask) else None
    return {
        "station_m": round(float(distance), 2),
        "centerline_m": None if not np.isfinite(sample(src, [p.x], [p.y])[0]) else round(float(sample(src, [p.x], [p.y])[0]), 4),
        "representative_road_surface_m": q(central, 50),
        "road_crown_proxy_m": q(central, 90),
        "gutter_shoulder_proxy_m": q(side, 10),
        "raw_minimum_m": float(np.nanmin(z[valid])) if np.any(valid) else None,
        "raw_maximum_m": float(np.nanmax(z[valid])) if np.any(valid) else None,
        "valid_samples": int(np.count_nonzero(valid)),
        "sample_count": int(len(offsets)),
        "offsets_m": [round(float(v), 2) for v in offsets],
        "elevations_m": [None if not np.isfinite(v) else round(float(v), 4) for v in z],
    }


def road_report(products: Path, output: Path, repo_root: Path):
    manifest = load_json(products / "native-dem-manifest.json")
    dem_path = products / manifest["products"]["0.25"]["dem_cog"]
    road_path = repo_root / "prototypes/inundation-explorer/road-profiles-acquired.geojson"
    roads = json.loads(road_path.read_text())
    results = {}
    with rasterio.open(dem_path) as src:
        for feature in roads["features"]:
            props = feature.get("properties", {})
            name = props.get("road", "Unknown road")
            line = shape(feature["geometry"])
            distances, points = line_points(line, 0.5)
            z = sample(src, [p.x for p in points], [p.y for p in points])
            valid = np.isfinite(z)
            profile = [{"station_m": round(float(d), 2), "elevation_m": None if not np.isfinite(v) else round(float(v), 4)}
                       for d, v in zip(distances, z)]
            if name not in results:
                results[name] = {"segments": [], "all_profile": []}
            results[name]["segments"].append({"objectid": props.get("objectid"), "profile": profile,
                                               "min_m": None if not np.any(valid) else float(np.nanmin(z)),
                                               "max_m": None if not np.any(valid) else float(np.nanmax(z)),
                                               "mean_m": None if not np.any(valid) else float(np.nanmean(z)),
                                               "source": props.get("source")})
            low_indices = np.where(valid)[0]
            if len(low_indices):
                min_i = int(low_indices[np.nanargmin(z[valid])])
                stations = sorted(set([0.25, line.length * .25, line.length * .5, line.length * .75, line.length - .25,
                                       float(distances[min_i])]))
                sections = [cross_section(line, min(max(0.0, s), line.length), src) for s in stations]
            else:
                sections = []
            results[name]["segments"][-1]["cross_sections"] = sections
            results[name]["all_profile"].extend(profile)
        for name, item in results.items():
            vals = np.array([p["elevation_m"] for p in item["all_profile"] if p["elevation_m"] is not None])
            if not len(vals):
                continue
            # The rolling median is only an interpretation aid. Raw profiles and sections are retained unchanged.
            window = max(11, min(121, (len(vals) // 10) * 2 + 1))
            rolling = np.array([np.median(vals[max(0, i-window//2):min(len(vals), i+window//2+1)]) for i in range(len(vals))])
            depression = rolling - vals
            item["summary"] = {
                "raw_minimum": metric(np.min(vals)),
                "representative_terrain_centerline": metric(np.median(vals)),
                "road_crown_proxy": metric(np.percentile(vals, 90)),
                "broader_depression_floor": metric(np.percentile(vals[depression > 0.05], 50)) if np.any(depression > 0.05) else None,
                "broader_depression_sample_count": int(np.count_nonzero(depression > 0.05)),
                "point_density": "Not recomputed: the S5 artifact retains quality rasters and summary QA, not the classified point coordinate array.",
                "confidence": "25 cm native DEM support metrics are reported in terrain-quality-report.json; road-surface classes are terrain-derived proxies and not pavement/drainage measurements.",
            }
    report = {"schema_version": 2, "assignment": "ISSUE-034-S6", "dem_resolution_m": 0.25,
              "vertical_datum": "NAVD88", "method": "0.5 m longitudinal samples and 0.5 m transverse samples from the unmodified 25 cm DEM; rolling median is used only to flag broader depressions.",
              "localized_depression_policy": "Raw minimums are retained. A low isolated cell is not treated as representative road elevation or flood onset.",
              "roads": results}
    (output / "road-surface-analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def download_buildings(work: Path):
    archive = work / "Maine.geojson.zip"
    if not archive.exists():
        with urllib.request.urlopen(MICROSOFT_URL, timeout=240) as response, archive.open("wb") as out:
            while chunk := response.read(1024 * 1024):
                out.write(chunk)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with zipfile.ZipFile(archive) as z:
        member = next(name for name in z.namelist() if name.lower().endswith(".geojson"))
        z.extract(member, work)
    return work / member, digest


def band_stats(src, geom, water_levels_m):
    window = from_bounds(*geom.bounds, transform=src.transform).round_offsets().round_lengths()
    if window.width <= 0 or window.height <= 0:
        return {"supported": False}
    data = src.read(1, window=window).astype("float64")
    transform = src.window_transform(window)
    inside = geometry_mask([geom], out_shape=data.shape, transform=transform, invert=True)
    nodata = src.nodata if src.nodata is not None else -9999
    valid = inside & np.isfinite(data) & (data != nodata)
    values = data[valid]
    if not len(values):
        return {"supported": False, "supported_cells": 0}
    slope_x, slope_y = np.gradient(np.where(np.isfinite(data), data, np.nan), abs(transform.a), abs(transform.e))
    slope = np.sqrt(slope_x ** 2 + slope_y ** 2)
    slope_values = slope[valid & np.isfinite(slope)]
    depths = {f"{ft:g}ft": round(max(0.0, ft / FT_PER_M - float(np.nanmedian(values))), 3) for ft in water_levels_m}
    return {"supported": True, "supported_cells": int(len(values)), "min_m": float(np.min(values)),
            "median_m": float(np.median(values)), "max_m": float(np.max(values)),
            "slope_m_per_m_median": None if not len(slope_values) else float(np.median(slope_values)),
            "slope_m_per_m_p95": None if not len(slope_values) else float(np.percentile(slope_values, 95)),
            "static_depth_proxy_ft_at_median_ground": depths}


def building_report(products: Path, output: Path, work: Path):
    manifest = load_json(products / "native-dem-manifest.json")
    dem_path = products / manifest["products"]["0.25"]["dem_cog"]
    geojson, digest = download_buildings(work)
    buildings = gpd.read_file(geojson, bbox=(-70.410, 43.459, -70.368, 43.495)).to_crs(UTM)
    buildings.to_crs(WGS84).to_file(output / "buildings.geojson", driver="GeoJSON")
    bands = [(0, .5), (.5, 1), (1, 2), (2, 5), (5, 10)]
    levels = [11, 11.5, 12, 12.5, 13, 13.5, 14, 14.5, 15]
    aggregate = {f"{lo:g}-{hi:g}m": [] for lo, hi in bands}
    per_building = []
    with rasterio.open(dem_path) as src:
        for index, geom in enumerate(buildings.geometry):
            if geom is None or geom.is_empty:
                continue
            row = {"building_index": index, "bands": {}}
            for lo, hi in bands:
                ring = geom.buffer(hi).difference(geom.buffer(lo))
                stats = band_stats(src, ring, levels)
                row["bands"][f"{lo:g}-{hi:g}m"] = stats
                if stats.get("supported"):
                    aggregate[f"{lo:g}-{hi:g}m"].append(stats)
            per_building.append(row)
    summary = {}
    for key, rows in aggregate.items():
        summary[key] = {"building_count_with_supported_band": len(rows)}
        for field in ("min_m", "median_m", "max_m", "slope_m_per_m_median", "slope_m_per_m_p95"):
            vals = [float(r[field]) for r in rows if r.get(field) is not None]
            summary[key][field + "_across_buildings"] = None if not vals else {"min": min(vals), "median": statistics.median(vals), "max": max(vals)}
        for level in levels:
            vals = [r["static_depth_proxy_ft_at_median_ground"][f"{level:g}ft"] for r in rows if r.get("supported")]
            summary[key].setdefault("static_depth_proxy_ft_at_median_ground", {})[f"{level:g}ft"] = None if not vals else {"min": min(vals), "median": statistics.median(vals), "max": max(vals)}
    report = {"schema_version": 2, "assignment": "ISSUE-034-S6", "building_source": {"name": "Microsoft US Building Footprints", "archive": MICROSOFT_URL, "archive_sha256": digest, "geometry_crs": "EPSG:26919", "analytical_use": "exterior buffers only; interiors excluded", "display_source_separate": True},
              "dem": {"resolution_m": .25, "vertical_datum": "NAVD88"}, "summary_by_distance_band": summary,
              "building_count": len(per_building), "per_building": per_building,
              "limits": ["Bare-earth exterior terrain is not floor, basement, foundation or entrance elevation.", "Potential static depth is water-surface minus sampled ground only; it is not a flood prediction.", "Driveway connections are not asserted because an authoritative driveway geometry layer was not recovered."]}
    (output / "building-adjacent-analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def build_tiles(products: Path, output: Path, resolution_key="0.25", tile_size=512, water_geojson=None):
    manifest = load_json(products / "native-dem-manifest.json")
    product = manifest["products"][resolution_key]
    dem_path = products / product["dem_cog"]
    tiles = []
    suffix = "25cm" if resolution_key == "0.25" else "1m"
    tile_dir = output / f"terrain-tiles-{suffix}"; tile_dir.mkdir(parents=True, exist_ok=True)
    water_geometries = []
    if water_geojson and Path(water_geojson).exists():
        water_geometries = [shape(f["geometry"]) for f in load_json(water_geojson).get("features", []) if f.get("geometry")]
    with rasterio.open(dem_path) as src:
        width, height = src.width, src.height
        for row0 in range(0, height, tile_size):
            for col0 in range(0, width, tile_size):
                h, w = min(tile_size, height - row0), min(tile_size, width - col0)
                arr = src.read(1, window=((row0, row0+h), (col0, col0+w))).astype("float32")
                encoded = np.full((tile_size, tile_size), -32768, dtype="<i2")
                nodata = src.nodata if src.nodata is not None else -9999
                valid = np.isfinite(arr) & (arr != nodata)
                encoded[:h, :w][valid] = np.clip(np.rint(arr[valid] * 100), -32767, 32767).astype("int16")
                water = np.zeros((tile_size, tile_size), dtype="uint8")
                bounds = src.window_bounds(((row0, row0+h), (col0, col0+w)))
                if water_geometries:
                    water[:h, :w] = geometry_mask(water_geometries, out_shape=(h, w), transform=src.window_transform(((row0, row0+h), (col0, col0+w))), invert=True).astype("uint8")
                name = f"r{row0//tile_size:04d}_c{col0//tile_size:04d}.bin.gz"
                (tile_dir / name).write_bytes(gzip.compress(encoded.tobytes() + water.tobytes(), compresslevel=9, mtime=0))
                wgs = gpd.GeoSeries([box(bounds.left, bounds.bottom, bounds.right, bounds.top)], crs=UTM).to_crs(WGS84).total_bounds.tolist()
                tiles.append({"row": row0//tile_size, "col": col0//tile_size, "path": f"terrain-tiles-{suffix}/{name}", "width": w, "height": h, "bbox_utm19n": [bounds.left, bounds.bottom, bounds.right, bounds.top], "bbox_wgs84": [wgs[0], wgs[1], wgs[2], wgs[3]]})
    tile_index = {"schema_version": 1, "encoding": "gzip-compressed int16 centimetres followed by uint8 permanent-water mask; little-endian; -32768 elevation nodata", "tile_size": tile_size, "source_resolution_m": float(resolution_key), "crs": UTM, "vertical_datum": "NAVD88", "permanent_water_mask": bool(water_geometries), "tiles": tiles}
    (output / f"terrain-tile-index-{suffix}.json").write_text(json.dumps(tile_index, indent=2) + "\n")
    if suffix == "25cm":
        (output / "terrain-tile-index.json").write_text(json.dumps(tile_index, indent=2) + "\n")
    return tile_index


def fetch_permanent_water(products: Path, output: Path):
    manifest = load_json(products / "native-dem-manifest.json")
    xmin, ymin, xmax, ymax = manifest["buffered_aoi_utm19n"]
    query = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/12/query"
    params = {"where": "1=1", "geometry": f"{xmin},{ymin},{xmax},{ymax}",
              "geometryType": "esriGeometryEnvelope", "inSR": "26919",
              "spatialRel": "esriSpatialRelIntersects", "outFields": "OBJECTID,GNIS_NAME",
              "returnGeometry": "true", "outSR": "26919", "f": "geojson",
              "resultRecordCount": "2000"}
    request = urllib.request.Request(query + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "SacoCast-Research/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        data = json.load(response)
    if data.get("type") != "FeatureCollection":
        raise RuntimeError("USGS NHD query did not return a FeatureCollection")
    for feature in data.get("features", []):
        feature["properties"] = {"source": "USGS National Hydrography Dataset Waterbody Large Scale", **feature.get("properties", {})}
    (output / "permanent-water.geojson").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    return {"source": "USGS National Hydrography Dataset", "layer": 12, "url": query,
            "crs": UTM, "feature_count": len(data.get("features", [])), "ocean_connectivity_required": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--products", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    args = ap.parse_args(); args.output.mkdir(parents=True, exist_ok=True); args.work.mkdir(parents=True, exist_ok=True)
    quality = normalize_qa(args.products, args.output)
    water = fetch_permanent_water(args.products, args.output)
    roads = road_report(args.products, args.output, args.repo_root)
    buildings = building_report(args.products, args.output, args.work)
    tiles = build_tiles(args.products, args.output, "0.25", water_geojson=args.output / "permanent-water.geojson")
    overview_tiles = build_tiles(args.products, args.output, "1.0", water_geojson=args.output / "permanent-water.geojson")
    summary = {"schema_version": 1, "assignment": "ISSUE-034-S6", "source_artifact": {"run_id": 52988002060, "artifact_id": 18341739176, "sha256": "05f384ba3054b8568c74195a6ae19a675cfdba3d94f6288d42a46e08329a42f0"}, "outputs": {"quality_categories": len(quality["categories"]), "roads": sorted(roads["roads"]), "building_count": buildings["building_count"], "terrain_tiles_25cm": len(tiles["tiles"]), "terrain_tiles_1m": len(overview_tiles["tiles"]), "permanent_water_features": water["feature_count"]}, "permanent_water": water}
    (args.output / "s6-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (args.output / "analysis-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
