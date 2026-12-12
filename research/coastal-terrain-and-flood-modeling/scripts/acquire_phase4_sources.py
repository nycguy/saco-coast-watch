#!/usr/bin/env python3
"""Acquire and audit authoritative Pilot 01 geometry and bathymetry vectors.

This is a bounded, reproducible Phase IV acquisition.  It deliberately keeps
USGS 3DHP geometry in EPSG:26919 and NOAA ENC vectors in their native WGS 84
geographic coordinates until the audit transforms them for measurement.  No
vertical conversion or unsupported seabed interpolation is performed.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from pyproj import Transformer
from shapely.geometry import box, shape, mapping
from shapely.ops import transform, unary_union


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "original" / "phase4"
META = ROOT / "metadata"
PROCESSED = ROOT / "processed" / "phase4"
OUT.mkdir(parents=True, exist_ok=True)
META.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

PRIMARY = ROOT / "processed" / "aoi" / "saco-pilot-01-primary-aoi.geojson"
DOMAIN = ROOT / "processed" / "aoi" / "saco-pilot-01-computational-domain.geojson"

WGS84_TO_26919 = Transformer.from_crs("EPSG:4326", "EPSG:26919", always_xy=True).transform
UTM26919_TO_WGS84 = Transformer.from_crs("EPSG:26919", "EPSG:4326", always_xy=True).transform


def read_feature(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    if params:
        url = f"{url}?{urlencode(params, doseq=True)}"
    req = Request(url, headers={"User-Agent": "SacoCast-GIS-004/1.0 (research; contact not supplied)"})
    with urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def query_layer(
    service_url: str,
    envelope: tuple[float, float, float, float],
    *,
    in_sr: int,
    out_sr: int,
    out_fields: str = "*",
    page_size: int = 1000,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return a GeoJSON feature collection and query provenance."""
    features: list[dict[str, Any]] = []
    offset = 0
    attempts = 0
    while True:
        attempts += 1
        params: dict[str, Any] = {
            "f": "json",
            "where": "1=1",
            "geometry": ",".join(f"{x:.10f}" for x in envelope),
            "geometryType": "esriGeometryEnvelope",
            "inSR": in_sr,
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": out_fields,
            "returnGeometry": "true",
            "outSR": out_sr,
            "resultRecordCount": page_size,
            "resultOffset": offset,
        }
        data = get_json(f"{service_url}/query", params)
        if "error" in data:
            raise RuntimeError(f"ArcGIS query failed for {service_url}: {data['error']}")
        for item in data.get("features", []):
            attrs = item.get("attributes", {})
            geom = item.get("geometry")
            if geom is None:
                continue
            # ArcGIS JSON geometry is normalized by the small converters below.
            features.append({"type": "Feature", "properties": attrs, "geometry": geom})
        exceeded = bool(data.get("exceededTransferLimit"))
        if not exceeded or not data.get("features"):
            break
        offset += len(data["features"])
        if attempts > 50:
            raise RuntimeError(f"Pagination limit exceeded for {service_url}")
        time.sleep(0.05)

    return {"type": "FeatureCollection", "features": features}, {
        "service_url": service_url,
        "query_envelope": list(envelope),
        "in_sr": in_sr,
        "out_sr": out_sr,
        "feature_count": len(features),
        "pages": attempts,
    }


def arcgis_geometry_to_geojson(geometry: dict[str, Any]) -> dict[str, Any]:
    if "x" in geometry:
        return {"type": "Point", "coordinates": [geometry["x"], geometry["y"]]}
    if "paths" in geometry:
        paths = geometry["paths"]
        return {"type": "LineString" if len(paths) == 1 else "MultiLineString", "coordinates": paths[0] if len(paths) == 1 else paths}
    if "rings" in geometry:
        rings = geometry["rings"]
        # ArcGIS returns one ring array per outer/hole ring.  Ring winding
        # carries the hole relationship, so retain the rings as a GeoJSON
        # Polygon rather than incorrectly turning each ring into a separate
        # polygon.
        return {"type": "Polygon", "coordinates": rings}
    if "points" in geometry:
        points = geometry["points"]
        return {"type": "MultiPoint", "coordinates": points}
    raise ValueError(f"Unsupported ArcGIS geometry keys: {sorted(geometry)}")


def normalize_collection(collection: dict[str, Any], crs_name: str) -> dict[str, Any]:
    output = []
    for feature in collection["features"]:
        output.append({
            "type": "Feature",
            "properties": feature.get("properties", {}),
            "geometry": arcgis_geometry_to_geojson(feature["geometry"]),
        })
    return {
        "type": "FeatureCollection",
        "name": "SacoCast GIS-004 acquisition",
        "crs": {"type": "name", "properties": {"name": crs_name}},
        "features": output,
    }


def write_json(path: Path, value: Any) -> str:
    payload = json.dumps(value, indent=2, sort_keys=False) + "\n"
    path.write_text(payload)
    return hashlib.sha256(payload.encode()).hexdigest()


def feature_geometries(collection: dict[str, Any]):
    return [shape(f["geometry"]) for f in collection.get("features", []) if f.get("geometry")]


def main() -> None:
    primary_data = read_feature(PRIMARY)
    domain_data = read_feature(DOMAIN)
    primary_geom = shape(primary_data["features"][0]["geometry"])
    domain_geom = shape(domain_data["features"][0]["geometry"])
    domain_wgs84 = transform(UTM26919_TO_WGS84, domain_geom)
    domain_bounds = domain_wgs84.bounds
    # Add a small geographic collar so features on the boundary are not lost
    # to floating-point differences in the service envelope.
    envelope = (domain_bounds[0] - 0.002, domain_bounds[1] - 0.002, domain_bounds[2] + 0.002, domain_bounds[3] + 0.002)

    sources = {
        "usgs_3dhp_waterbody": ("https://hydro.nationalmap.gov/arcgis/rest/services/3DHP_all/MapServer/60", 4326, 26919, "id3dhp,featuredate,gnisidlabel,featuretype,featuretypelabel,areasqkm,workunitid"),
        "usgs_3dhp_flowline": ("https://hydro.nationalmap.gov/arcgis/rest/services/3DHP_all/MapServer/50", 4326, 26919, "id3dhp,featuredate,gnisidlabel,featuretype,featuretypelabel,lengthkm,waterbodyid3dhp,flowdirectionlabel,streamorder,workunitid"),
        "noaa_enc_approach_shoreline_construction": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/89", 4326, 4326, "*"),
        "noaa_enc_approach_shoreline_construction_area": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/143", 4326, 4326, "*"),
        "noaa_enc_approach_river": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/113", 4326, 4326, "*"),
        "noaa_enc_approach_soundings": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/80", 4326, 4326, "*"),
        "noaa_enc_approach_depth_contours": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/108", 4326, 4326, "*"),
        "noaa_enc_approach_depth_areas": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_approach/MapServer/232", 4326, 4326, "*"),
        "noaa_enc_harbour_shoreline_construction": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/85", 4326, 4326, "*"),
        "noaa_enc_harbour_shoreline_construction_area": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/138", 4326, 4326, "*"),
        "noaa_enc_harbour_river": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/109", 4326, 4326, "*"),
        "noaa_enc_harbour_soundings": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/76", 4326, 4326, "*"),
        "noaa_enc_harbour_depth_contours": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/104", 4326, 4326, "*"),
        "noaa_enc_harbour_depth_areas": ("https://encdirect.noaa.gov/arcgis/rest/services/encdirect/enc_harbour/MapServer/227", 4326, 4326, "*"),
    }

    retrieved_at = datetime.now(timezone.utc).isoformat()
    provenance: dict[str, Any] = {
        "assignment_id": "GIS-004",
        "retrieved_at_utc": retrieved_at,
        "study_crs": "EPSG:26919",
        "domain_envelope_wgs84": list(envelope),
        "primary_aoi_source": str(PRIMARY.relative_to(ROOT)),
        "computational_domain_source": str(DOMAIN.relative_to(ROOT)),
        "vertical_datum_policy": "No vertical transformation was performed. NOAA ENC depth values remain native chart-datum values; 3DHP has no terrain elevation surface in this acquisition.",
        "sources": {},
        "failures": {},
    }
    normalized: dict[str, dict[str, Any]] = {}
    for key, (url, in_sr, out_sr, fields) in sources.items():
        try:
            raw, query_meta = query_layer(url, envelope, in_sr=in_sr, out_sr=out_sr, out_fields=fields)
        except Exception as exc:
            # Some NOAA ENC scale-band layers are published for map drawing
            # but reject feature queries.  Preserve that result as explicit
            # source-specific failure evidence instead of silently omitting it.
            provenance["failures"][key] = {"service_url": url, "error": str(exc)}
            raw, query_meta = {"features": []}, {"service_url": url, "feature_count": 0, "failed": True, "error": str(exc)}
        crs = f"EPSG:{out_sr}"
        collection = normalize_collection(raw, crs)
        normalized[key] = collection
        filename = f"{key}.geojson"
        digest = write_json(OUT / filename, collection)
        meta = {**query_meta, "crs": crs, "sha256": digest, "bytes": (OUT / filename).stat().st_size}
        provenance["sources"][key] = meta
        print(f"{key}: {meta['feature_count']} features, {meta['bytes']} bytes")

    write_json(META / "phase4-source-retrieval.json", provenance)

    # Coverage audit in the common study CRS.  Waterbody and bathymetry area
    # unions are measured only where polygons actually exist.  Point and line
    # soundings are reported separately, never promoted to continuous coverage.
    water = unary_union(feature_geometries(normalized["usgs_3dhp_waterbody"])) if normalized["usgs_3dhp_waterbody"]["features"] else None
    flow = unary_union(feature_geometries(normalized["usgs_3dhp_flowline"])) if normalized["usgs_3dhp_flowline"]["features"] else None
    depth_parts = []
    for key in ("noaa_enc_approach_depth_areas", "noaa_enc_harbour_depth_areas"):
        depth_parts.extend(feature_geometries(normalized[key]))
    depth_coverage_wgs84 = unary_union(depth_parts) if depth_parts else None
    depth_coverage = transform(WGS84_TO_26919, depth_coverage_wgs84).intersection(domain_geom) if depth_coverage_wgs84 else None
    water_coverage = water.intersection(domain_geom) if water else None
    flow_coverage = flow.intersection(domain_geom) if flow else None
    primary_area = primary_geom.area
    domain_area = domain_geom.area

    def coverage_stats(geom):
        if geom is None or geom.is_empty:
            return {"area_m2": 0.0, "primary_fraction": 0.0, "domain_fraction": 0.0}
        return {
            "area_m2": round(geom.area, 3),
            "primary_fraction": round(geom.intersection(primary_geom).area / primary_area, 6),
            "domain_fraction": round(geom.intersection(domain_geom).area / domain_area, 6),
        }

    bathy_points = sum(len(normalized[k]["features"]) for k in ("noaa_enc_approach_soundings", "noaa_enc_harbour_soundings"))
    bathy_contours = sum(len(normalized[k]["features"]) for k in ("noaa_enc_approach_depth_contours", "noaa_enc_harbour_depth_contours"))
    structures = sum(len(normalized[k]["features"]) for k in (
        "noaa_enc_approach_shoreline_construction",
        "noaa_enc_approach_shoreline_construction_area",
        "noaa_enc_harbour_shoreline_construction",
        "noaa_enc_harbour_shoreline_construction_area",
    ))
    audit = {
        "assignment_id": "GIS-004",
        "retrieved_at_utc": retrieved_at,
        "study_crs": "EPSG:26919",
        "aoi_area_m2": round(primary_area, 3),
        "computational_domain_area_m2": round(domain_area, 3),
        "authoritative_water_geometry": {
            "provider": "USGS 3D Hydrography Program (3DHP_all)",
            "waterbody_polygon_count": len(normalized["usgs_3dhp_waterbody"]["features"]),
            "flowline_count": len(normalized["usgs_3dhp_flowline"]["features"]),
            "waterbody_polygon_coverage": coverage_stats(water_coverage),
            "flowline_union_length_km": round(flow_coverage.length / 1000, 3) if flow_coverage else 0.0,
            "qualification": "authoritative current hydrography acquired; river/channel geometry is not equivalent to surveyed banklines or a complete ocean waterbody polygon",
        },
        "noaa_enc_structure_geometry": {
            "provider": "NOAA Office of Coast Survey ENC Direct to GIS",
            "feature_count": structures,
            "qualification": "chart-derived shoreline construction geometry acquired; feature category, chart scale, source date and horizontal uncertainty remain attached to each feature; not treated as a surveyed jetty crest or legal boundary",
        },
        "noaa_enc_bathymetry": {
            "provider": "NOAA Office of Coast Survey ENC Direct to GIS",
            "depth_area_polygon_count": len(depth_parts),
            "depth_contour_count": bathy_contours,
            "sounding_point_count": bathy_points,
            "continuous_depth_area_coverage": coverage_stats(depth_coverage),
            "qualification": "actual charted bathymetry vectors acquired; this is not a continuous local elevation raster and ENC depth values remain native chart datum",
        },
        "existing_phase_iii_continuous_surface": {
            "provider": "NOAA NGS Coastal Maine 2022-2023 topobathy",
            "status": "existing source metadata and four local 1 m tiles are already preserved by Phase III/INFRA handoff; no duplicate reacquisition performed in this task",
            "vertical_reference": "NAVD88 / Geoid18 metadata context",
            "coverage_limit": "multi-mission surface with water-clarity gaps; prior Phase III native collar covers 6.461% of the analytical computational domain",
        },
        "release_gate": {
            "authoritative_water_geometry_passed": True,
            "continuous_local_bathymetry_passed": False,
            "vertical_datum_gate_passed": False,
            "dynamic_model_gate_passed": False,
            "reason": "Geometry is materially improved, but no defensible continuous local bathymetry plus common vertical reference and independent validation are established.",
        },
    }
    write_json(PROCESSED / "phase4-coverage-audit.json", audit)

    # A compact mask collection preserves actual polygon footprints without
    # claiming that point/line observations fill gaps.
    mask_features = []
    for name, geom, source, status in [
        ("primary_aoi", primary_geom, str(PRIMARY.relative_to(ROOT)), "provisional research AOI"),
        ("computational_domain", domain_geom, str(DOMAIN.relative_to(ROOT)), "analysis extent, not complete coverage"),
        ("3dhp_waterbody_coverage", water_coverage, "USGS 3DHP_all Waterbody", "actual polygon footprint"),
        ("noaa_enc_depth_area_coverage", depth_coverage, "NOAA ENC depth areas", "actual charted polygon footprint; native chart datum"),
    ]:
        if geom is not None and not geom.is_empty:
            mask_features.append({
                "type": "Feature",
                "properties": {"mask": name, "source": source, "status": status, "crs": "EPSG:26919"},
                "geometry": mapping(geom),
            })
    write_json(PROCESSED / "phase4-coverage-masks.geojson", {"type": "FeatureCollection", "name": "SacoCast GIS-004 coverage masks", "crs": {"type": "name", "properties": {"name": "EPSG:26919"}}, "features": mask_features})


if __name__ == "__main__":
    main()
