#!/usr/bin/env python3
"""Developed-area QA for the native ISSUE-034 DEM products.

This is a screening and evidence layer, not a survey.  Maine ESCB/Microdot
building outlines are used for building masks; OSM building geometry is never
used.  Roads, parking and vegetation remain public screening masks only.
The LiDAR-derived raster and withheld ground points remain the elevation
source.  Missing OSM features, catch basins, curbs, floors, foundations and
entrances are reported as unknown rather than inferred.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
import requests
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree

UTM = "EPSG:26919"
WGS84 = "EPSG:4326"
AOI = (-70.410, 43.459, -70.368, 43.495)
OVERPASS = "https://overpass-api.de/api/interpreter"
MICRODOT_BUILDINGS = "https://gis.maine.gov/mapservices/rest/services/escb/escbContributorFeature/FeatureServer/25"


def clean(geometries):
    return [g.buffer(0) if not g.is_valid else g for g in geometries if g and not g.is_empty]


def osm_features():
    query = f"""[out:json][timeout:180];(
      way[highway]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
      way[building]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
      way[amenity=parking]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
      way[parking]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
      node[highway=storm_drain]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
      way[landuse~"residential|grass|meadow|forest|recreation_ground"]({AOI[1]},{AOI[0]},{AOI[3]},{AOI[2]});
    );out tags geom;"""
    response = requests.post(OVERPASS, data=query, timeout=240)
    response.raise_for_status()
    elements = response.json().get("elements", [])
    roads, buildings, parking, vegetation, drains = [], [], [], [], []
    for item in elements:
        tags = item.get("tags", {})
        coords = [(p["lon"], p["lat"]) for p in item.get("geometry", [])]
        if item["type"] == "node" and tags.get("highway") == "storm_drain":
            drains.append(Point(item["lon"], item["lat"]))
            continue
        if len(coords) < 2:
            continue
        is_closed = coords[0] == coords[-1]
        if "building" in tags and is_closed and len(coords) >= 4:
            buildings.append((Polygon(coords), tags))
        highway = tags.get("highway")
        if highway:
            roads.append((LineString(coords), tags))
        if (tags.get("amenity") == "parking" or "parking" in tags) and is_closed:
            parking.append((Polygon(coords), tags))
        if tags.get("landuse") in {"residential", "grass", "meadow", "forest", "recreation_ground"} and is_closed:
            vegetation.append((Polygon(coords), tags))
    return {"roads": roads, "buildings": buildings, "parking": parking,
            "vegetation": vegetation, "drains": drains, "element_count": len(elements)}


def microdot_buildings():
    """Retrieve the Maine ESCB/Microdot building outlines, never OSM buildings."""
    params = {
        "where": "1=1", "geometry": f"{AOI[0]},{AOI[1]},{AOI[2]},{AOI[3]}",
        "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects", "outFields": "OBJECTID",
        "returnGeometry": "true", "returnIdsOnly": "true", "f": "json",
    }
    response = requests.get(MICRODOT_BUILDINGS + "/query", params=params, timeout=90)
    response.raise_for_status()
    ids = response.json().get("objectIds", [])
    if not ids:
        raise RuntimeError("Microdot/Maine ESCB returned no building features")
    features = []
    for start in range(0, len(ids), 200):
        batch = ids[start:start + 200]
        batch_params = {"objectIds": ",".join(str(i) for i in batch),
                        "outFields": "*", "returnGeometry": "true", "f": "geojson"}
        item = requests.get(MICRODOT_BUILDINGS + "/query", params=batch_params, timeout=90)
        item.raise_for_status()
        geojson = item.json()
        features.extend(geojson.get("features", []))
    if len(features) != len(ids):
        raise RuntimeError(f"Microdot/Maine ESCB returned {len(features)} of {len(ids)} building features")
    buildings = []
    for feature in features:
        geom = shape(feature["geometry"])
        if geom.geom_type == "Polygon":
            buildings.append((geom, feature.get("properties", {})))
        elif geom.geom_type == "MultiPolygon":
            buildings.extend((part, feature.get("properties", {})) for part in geom.geoms)
    return buildings, len(features)


def fallback_roads(repo_root: Path):
    path = repo_root / "prototypes/inundation-explorer/road-profiles-acquired.geojson"
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    return [(shape(feature["geometry"]), {"name": feature.get("properties", {}).get("road", "unknown"),
                                          "highway": "fallback_acquired_profile"})
            for feature in data.get("features", [])]


def project_features(raw):
    out = {}
    for key in ("roads", "buildings", "parking", "vegetation"):
        if not raw[key]:
            out[key] = []
            continue
        geo = gpd.GeoDataFrame({"tags": [x[1] for x in raw[key]],
                                "geometry": [x[0] for x in raw[key]]}, crs=WGS84)
        projected = geo.to_crs(UTM)
        out[key] = list(zip(projected.geometry.tolist(), projected.tags.tolist()))
    out["drains"] = list(gpd.GeoSeries(raw["drains"], crs=WGS84).to_crs(UTM)) if raw["drains"] else []
    return out


def union(items):
    return unary_union(clean([x[0] if isinstance(x, tuple) else x for x in items])) if items else None


def road_mask(roads):
    widths = {"motorway": 8, "trunk": 7, "primary": 7, "secondary": 6,
              "tertiary": 6, "residential": 5, "unclassified": 5, "service": 4,
              "living_street": 5, "track": 3}
    return union([(geom.buffer(widths.get(tags.get("highway"), 5)), tags) for geom, tags in roads])


def read_quality(geom, paths):
    if geom is None or geom.is_empty:
        return {"area_m2": 0, "unsupported_area_fraction": None,
                "interpolation_distance_median": None, "interpolation_distance_p95": None}
    with rasterio.open(paths["dem"]) as dem_src:
        window = from_bounds(*geom.bounds, transform=dem_src.transform).round_offsets().round_lengths()
        if window.width <= 0 or window.height <= 0:
            return {"area_m2": 0}
        transform = dem_src.window_transform(window)
        shape_out = (int(window.height), int(window.width))
        inside = geometry_mask([geom], out_shape=shape_out, transform=transform, invert=True)
        arrays = {}
        for name in ("dem", "point_count", "interpolation_distance", "unsupported_mask"):
            with rasterio.open(paths[name]) as src:
                arrays[name] = src.read(1, window=window)
        cell_area = abs(transform.a * transform.e)
        area = float(np.count_nonzero(inside) * cell_area)
        valid = inside & (arrays["dem"] != -9999)
        interp = arrays["interpolation_distance"]
        interp_values = interp[inside & (interp > 0) & (interp != -9999)]
        return {
            "area_m2": area,
            "valid_dem_area_fraction": float(np.mean(valid[inside])) if np.any(inside) else None,
            "direct_cell_occupancy": float(np.mean(arrays["point_count"][inside] > 0)) if np.any(inside) else None,
            "interpolation_distance_median": float(np.median(interp_values)) if len(interp_values) else 0.0,
            "interpolation_distance_p95": float(np.percentile(interp_values, 95)) if len(interp_values) else 0.0,
            "unsupported_area_fraction": float(np.mean(arrays["unsupported_mask"][inside] == 1)) if np.any(inside) else None,
        }


def point_quality(geom, x, y, z, withheld, res):
    if geom is None or geom.is_empty:
        return {"ground_points": 0, "ground_density_per_m2": None, "point_spacing_median": None,
                "point_spacing_p95": None, "withheld_ground_points": 0}
    inside = np.asarray([geom.contains(Point(px, py)) for px, py in zip(x, y)], dtype=bool)
    px, py = x[inside], y[inside]
    area = max(float(geom.area), 1e-9)
    if len(px) > 1:
        tree = cKDTree(np.column_stack((px, py)))
        spacing = tree.query(np.column_stack((px, py)), k=2)[0][:, 1]
        spacing_median, spacing_p95 = float(np.median(spacing)), float(np.percentile(spacing, 95))
    else:
        spacing_median = spacing_p95 = None
    cells = np.floor(px / res).astype(np.int64) * 10_000_000 + np.floor(py / res).astype(np.int64)
    occupancy = float(len(np.unique(cells)) / max(area / (res * res), 1)) if len(px) else 0.0
    return {"ground_points": int(len(px)), "ground_density_per_m2": float(len(px) / area),
            "point_spacing_median": spacing_median, "point_spacing_p95": spacing_p95,
            "direct_cell_occupancy_from_points": occupancy,
            "withheld_ground_points": int(np.count_nonzero(withheld[inside]))}


def withheld_errors(geom, x, y, z, withheld, dem_path):
    if geom is None or geom.is_empty:
        return {"bias_m": None, "rmse_m": None, "median_abs_error_m": None, "p95_abs_error_m": None}
    inside = withheld & np.asarray([geom.contains(Point(px, py)) for px, py in zip(x, y)], dtype=bool)
    if not np.any(inside):
        return {"bias_m": None, "rmse_m": None, "median_abs_error_m": None, "p95_abs_error_m": None,
                "validation_status": "no_withheld_ground_points"}
    with rasterio.open(dem_path) as src:
        sampled = np.array([v[0] for v in src.sample(np.column_stack((x[inside], y[inside])))])
    ok = sampled != -9999
    err = sampled[ok] - z[inside][ok]
    if not len(err):
        return {"bias_m": None, "rmse_m": None, "median_abs_error_m": None, "p95_abs_error_m": None,
                "validation_status": "withheld_points_on_nodata"}
    return {"withheld_validation_count": int(len(err)), "bias_m": float(np.mean(err)),
            "rmse_m": float(np.sqrt(np.mean(err ** 2))),
            "median_abs_error_m": float(np.median(np.abs(err))),
            "p95_abs_error_m": float(np.percentile(np.abs(err), 95)),
            "validation_status": "withheld_ground_points"}


def fine_resolution_eval(categories, x, y, res):
    out = {}
    for name, geom in categories.items():
        if geom is None or geom.is_empty:
            continue
        inside = np.asarray([geom.contains(Point(px, py)) for px, py in zip(x, y)], dtype=bool)
        px, py = x[inside], y[inside]
        area = max(float(geom.area), 1e-9)
        cells = np.floor(px / res).astype(np.int64) * 10_000_000 + np.floor(py / res).astype(np.int64)
        occupancy = float(len(np.unique(cells)) / max(area / (res * res), 1)) if len(px) else 0.0
        spacing = None
        if len(px) > 1:
            spacing = float(np.median(cKDTree(np.column_stack((px, py))).query(np.column_stack((px, py)), k=2)[0][:, 1]))
        out[name] = {"resolution_m": res, "ground_points": int(len(px)),
                     "ground_density_per_m2": float(len(px) / area),
                     "direct_cell_occupancy_from_points": occupancy,
                     "median_ground_spacing_m": spacing,
                     "meaningful_additional_terrain_information": bool(occupancy >= 0.50 and spacing is not None and spacing <= 2 * res),
                     "accuracy_warning": "Finer raster sampling is not improved measurement accuracy."}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    started = time.monotonic()
    manifest = json.loads((args.output / "native-dem-manifest.json").read_text())
    product = manifest["products"]["0.25"]
    paths = {name: args.output / product[key] for name, key in {
        "dem": "dem_cog", "point_count": "point_count_cog", "interpolation_distance": "interpolation_distance_cog",
        "unsupported_mask": "unsupported_mask_cog"}.items()}
    points = np.load(args.work / "ground-points.npz")
    x, y, z, withheld = points["x"], points["y"], points["z"], points["withheld"].astype(bool)
    try:
        raw = osm_features()
        osm_status = {"status": "retrieved", "element_count": raw["element_count"], "source": OVERPASS,
                      "building_geometry_used": False}
    except Exception as exc:
        raw = {"roads": [], "buildings": [], "parking": [], "vegetation": [], "drains": [], "element_count": 0}
        osm_status = {"status": "unavailable", "error": str(exc), "source": OVERPASS,
                      "building_geometry_used": False}
    try:
        raw["buildings"], microdot_count = microdot_buildings()
        building_status = {"status": "retrieved", "feature_count": microdot_count,
                           "source": MICRODOT_BUILDINGS, "source_name": "Maine ESCB / Microdot",
                           "osm_buildings_used": False}
    except Exception as exc:
        raw["buildings"] = []
        building_status = {"status": "unavailable", "error": str(exc),
                           "source": MICRODOT_BUILDINGS, "source_name": "Maine ESCB / Microdot",
                           "osm_buildings_used": False}
    try:
        projected = project_features(raw)
    except Exception as exc:
        projected = {"roads": [], "buildings": [], "parking": [], "vegetation": [], "drains": []}
        osm_status = {"status": "projection_failed", "error": str(exc), "source": OVERPASS}
    if not projected["roads"]:
        projected["roads"] = fallback_roads(Path.cwd())
        if projected["roads"]:
            osm_status["fallback"] = "existing acquired road profile geometry; not authoritative road inventory"

    buildings = union(projected["buildings"])
    roads = road_mask(projected["roads"])
    parking = union(projected["parking"])
    vegetation = union(projected["vegetation"])
    aoi = box(*manifest["buffered_aoi_utm19n"])
    rings = {}
    if buildings:
        for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 5), (5, 10)):
            rings[f"building_adjacent_{lo:g}_{hi:g}m"] = buildings.buffer(hi).difference(buildings.buffer(lo))
    categories = {"overall_project": aoi, "paved_roads_osm_buffer": roads,
                  "driveways_and_parking_osm": parking, "building_adjacent_all":
                  buildings.buffer(10).difference(buildings) if buildings else None,
                  "residential_lawns_yards_proxy": vegetation.difference(roads).difference(buildings) if vegetation else None,
                  "vegetated_areas_proxy": vegetation.difference(buildings) if vegetation else None}
    categories.update(rings)
    results = {}
    for name, geom in categories.items():
        geom = geom.intersection(aoi) if geom else None
        results[name] = {"source_geometry": "OSM public geometry mask" if name != "overall_project" else "buffered requested AOI",
                         **point_quality(geom, x, y, z, withheld, .25),
                         **read_quality(geom, paths), **withheld_errors(geom, x, y, z, withheld, paths["dem"])}
    fine_categories = {k: categories[k] for k in ("paved_roads_osm_buffer", "driveways_and_parking_osm", "building_adjacent_all")}
    output = {"schema_version": 1, "assignment": "ISSUE-034-S5", "status": "developed_area_priority_qa",
              "source": {"native_dem_resolution_m": .25, "vertical_datum": "NAVD88 / Geoid18 source collection",
        "feature_geometry": "Maine ESCB/Microdot outlines are the building mask; roads, parking and vegetation are screening geometry.",
                         "osm": osm_status, "microdot_buildings": building_status},
              "priorities": ["roads and transportation surfaces", "buildings and adjacent land", "other developed inland terrain", "beaches/dunes/coastal terrain"],
              "categories": results,
              "fine_resolution_evaluation": {"10cm": fine_resolution_eval(fine_categories, x, y, .10),
                                              "12.5cm": fine_resolution_eval(fine_categories, x, y, .125)},
              "feature_limits": {"catch_basins": {"verified_count": len(projected["drains"]), "status": "OSM-only; absence is unknown"},
                                "curbs_gutters_crowns": "not directly classified by this workflow; use source-supported terrain profiles only",
                                "building_interiors": "excluded from exterior buffers; no floor, basement or foundation elevation inference",
                                "entrances_walkways": "not available unless represented in source geometry",
                                "ocean_connectivity": "not required for static terrain screening"},
              "processing_seconds": round(time.monotonic() - started, 2)}
    (args.output / "developed-area-qa.json").write_text(json.dumps(output, indent=2) + "\n")
    (args.output / "developed-area-osm-source.json").write_text(json.dumps({"source": osm_status, "retrieved_at_epoch": time.time()}, indent=2) + "\n")
    print(json.dumps({"status": output["status"], "osm_status": osm_status["status"], "categories": len(results),
                      "fine_resolution_categories": len(fine_categories), "processing_seconds": output["processing_seconds"]}, indent=2))


if __name__ == "__main__":
    main()

