#!/usr/bin/env python3
"""Compact, deterministic S5/S7 bathymetry and spatial-validation gate audit.

The script uses only recovered local derivatives and source-specific archives.
It never converts vertical datums, creates flood geometry, or treats charted
depths as a terrain surface.  Output is intentionally sanitized: no Drive IDs,
signed URLs, credentials, or raw restricted records are emitted.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median

from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shp_transform, unary_union


ROOT = Path("/tmp/sacocast-gates")
GIS = ROOT / "work/gis004/research/coastal-terrain-and-flood-modeling"
IMPACT = ROOT / "work/impact/.impact-package/data/research/impact-001"
OUT = ROOT / "results"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_fc(path: Path):
    return load_json(path)


def valid_geometries(fc):
    return [shape(f["geometry"]) for f in fc.get("features", []) if f.get("geometry")]


def numeric(values):
    return sorted(float(v) for v in values if isinstance(v, (int, float)) and math.isfinite(float(v)))


def stats(values):
    vals = numeric(values)
    return {
        "count": len(vals),
        "minimum": vals[0] if vals else None,
        "maximum": vals[-1] if vals else None,
        "median": median(vals) if vals else None,
        "mean": mean(vals) if vals else None,
    }


def footprint(path: Path, source_crs: str, aoi, domain, transformer=None):
    fc = read_fc(path)
    geoms = valid_geometries(fc)
    if transformer:
        geoms = [shp_transform(transformer.transform, g) for g in geoms]
    union = unary_union(geoms) if geoms else None
    return {
        "file": path.name,
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "source_crs": source_crs,
        "feature_count": len(fc.get("features", [])),
        "geometry_count": len(geoms),
        "geometry_types": dict(sorted(Counter(g.geom_type for g in geoms).items())),
        "union_area_m2": round(union.area, 3) if union and union.geom_type not in ("LineString", "MultiLineString", "Point", "MultiPoint") else None,
        "primary_intersection_m2": round(union.intersection(aoi).area, 3) if union and union.geom_type not in ("LineString", "MultiLineString", "Point", "MultiPoint") else None,
        "domain_intersection_m2": round(union.intersection(domain).area, 3) if union and union.geom_type not in ("LineString", "MultiLineString", "Point", "MultiPoint") else None,
    }


def fraction(n, d):
    return round(n / d, 9) if n is not None and d else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    masks = read_fc(GIS / "processed/phase4/phase4-coverage-masks.geojson")
    mask_by_name = {f["properties"]["mask"]: shape(f["geometry"]) for f in masks["features"]}
    aoi = mask_by_name["primary_aoi"]
    domain = mask_by_name["computational_domain"]
    aoi_area = aoi.area
    domain_area = domain.area

    to_26919 = Transformer.from_crs("EPSG:4326", "EPSG:26919", always_xy=True)
    bath = GIS / "original/phase4/noaa_enc_harbour_depth_areas.geojson"
    contours = GIS / "original/phase4/noaa_enc_harbour_depth_contours.geojson"
    soundings = GIS / "original/phase4/noaa_enc_harbour_soundings.geojson"
    water = GIS / "original/phase4/usgs_3dhp_waterbody.geojson"
    flow = GIS / "original/phase4/usgs_3dhp_flowline.geojson"

    bath_cov = footprint(bath, "EPSG:4326", aoi, domain, to_26919)
    water_cov = footprint(water, "EPSG:26919", aoi, domain)
    flow_cov = footprint(flow, "EPSG:26919", aoi, domain)
    contour_fc = read_fc(contours)
    sounding_fc = read_fc(soundings)
    contour_vals = [f.get("properties", {}).get("VALDCO") for f in contour_fc.get("features", [])]
    sounding_vals = [f.get("properties", {}).get("Z") for f in sounding_fc.get("features", [])]

    source_files = [bath, contours, soundings, water, flow,
                    GIS / "processed/phase4/phase4-coverage-masks.geojson",
                    GIS / "processed/phase4/phase4-coverage-audit.json",
                    GIS / "processed/phase4/vertical-datum-audit.json"]

    candidates = load_json(IMPACT / "calibration-candidates.json")["candidates"]
    evidence = {r["record_id"]: r for r in load_json(IMPACT / "evidence-records.json")["records"]}
    sources = {s["source_id"]: s for s in load_json(IMPACT / "source-register.json")["sources"]}
    candidate_rows = []
    for c in sorted(candidates, key=lambda x: (x.get("priority", 999), x["candidate_id"])):
        evs = [evidence[eid] for eid in c.get("evidence_record_ids", []) if eid in evidence]
        src_ids = sorted({sid for e in evs for sid in e.get("source_ids", [])})
        src_rows = [sources[sid] for sid in src_ids if sid in sources]
        rights = sorted({s.get("rights_status", "unknown") for s in src_rows})
        types = sorted({s.get("source_type", "unknown") for s in src_rows})
        official_or_research = any(
            "official" in t or "municipal" in t or "government" in t or "research" in t
            for t in types
        )
        link_only = any("copyrighted" in r or "link_only" in r for r in rights)
        candidate_rows.append({
            "candidate_id": c["candidate_id"],
            "priority": c.get("priority"),
            "event_id": c.get("event_id"),
            "role": c.get("role"),
            "strength": c.get("strength"),
            "spatial_precision": c.get("spatial_precision"),
            "temporal_precision": c.get("temporal_precision"),
            "source_ids": src_ids,
            "source_types": types,
            "rights_statuses": rights,
            "has_geometry": any(e.get("geometry") for e in evs),
            "official_or_research_lead": official_or_research and not link_only,
            "qualified_for_spatial_calibration_now": False,
            "gate": c.get("gate"),
        })

    vertical_matrix = [
        {
            "source": "USGS 2020 DEM / Phase III terrain collar",
            "native_vertical_reference": "NAVD88 / Geoid18 metadata context",
            "native_units": "metres",
            "conversion_performed": False,
            "qualified_use": "terrain elevation screening and road-centerline context",
            "gate": "not pavement certification; collar coverage incomplete",
        },
        {
            "source": "NOAA 2022-2023 topobathymetric tiles",
            "native_vertical_reference": "NAVD88 / Geoid18 metadata context",
            "native_units": "metres",
            "conversion_performed": False,
            "qualified_use": "existing local surface metadata and coverage assessment",
            "gate": "continuous local bathymetry not established due water-clarity gaps",
        },
        {
            "source": "NOAA ENC harbour depth areas, contours and soundings",
            "native_vertical_reference": "native chart datum; field VERDAT is null in recovered vectors",
            "native_units": "native charted depth attributes; not converted",
            "conversion_performed": False,
            "qualified_use": "charted bathymetry footprint and independent context only",
            "gate": "not mergeable into NAVD88 terrain without datum and source qualification",
        },
        {
            "source": "USGS 3DHP waterbody and flowline",
            "native_vertical_reference": "hydrography geometry; no terrain elevation surface",
            "native_units": "geometry and feature attributes",
            "conversion_performed": False,
            "qualified_use": "water geometry and connectivity context",
            "gate": "not a bathymetry or elevation surface",
        },
        {
            "source": "USGS Camp Ellis gage",
            "native_vertical_reference": "feet above NAVD88, radar",
            "native_units": "feet",
            "conversion_performed": False,
            "qualified_use": "native observation context only",
            "gate": "sensor-zero benchmark tie unresolved",
        },
        {
            "source": "NOAA VDatum samples",
            "native_vertical_reference": "NAVD88 / Geoid18 to modelled MLLW crosswalk",
            "native_units": "metres",
            "conversion_performed": False,
            "qualified_use": "modelled crosswalk evidence and uncertainty review",
            "gate": "does not authorize sensor-zero tie or production conversion",
        },
    ]

    rights_matrix = [
        {
            "source": "USGS 3DHP",
            "rights_status": "public government service; compact derivative attribution required",
            "redistribution": "compact geometry derivative only in this artifact",
            "raw_status": "not copied into output",
        },
        {
            "source": "NOAA ENC Direct to GIS",
            "rights_status": "public government chart service; source/chart attribution required",
            "redistribution": "compact footprint statistics and native-value summaries only",
            "raw_status": "not copied into output",
        },
        {
            "source": "NOAA NGS topobathy / USGS DEM archive",
            "rights_status": "source-specific archive retained privately; reuse terms not broadened here",
            "redistribution": "sanitized statistics and hashes only",
            "raw_status": "private source archive not emitted",
        },
        {
            "source": "Maine Geological Survey / NSS exhibit",
            "rights_status": "public exhibit metadata; complete archive/reuse permission not qualified",
            "redistribution": "public exhibit counts and derived qualification only",
            "raw_status": "complete private archive not emitted",
        },
        {
            "source": "UNE independent dune dataset",
            "rights_status": "research dataset terms not qualified in recovered evidence",
            "redistribution": "metadata/derived lead only pending permission review",
            "raw_status": "no raw data emitted",
        },
        {
            "source": "Official state/municipal impact records",
            "rights_status": "government or municipal public documents",
            "redistribution": "derived facts and source links only",
            "raw_status": "no full source captures emitted",
        },
        {
            "source": "Copyrighted news/media records",
            "rights_status": "copyrighted; link-only",
            "redistribution": "not eligible for spatial calibration artifact",
            "raw_status": "no article or image copied",
        },
    ]

    result = {
        "schema_version": "sci-002-gates-qualification-1.0",
        "assignment": "SCI-002 continuation S5/S7",
        "generated_utc": "2026-12-13T00:00:00Z",
        "method": {
            "projection_for_area": "EPSG:26919",
            "vertical_conversion": False,
            "area_method": "Shapely unary union and intersection after explicit WGS84 to EPSG:26919 horizontal reprojection",
            "dynamic_model": False,
            "geometry_invention": False,
        },
        "input_manifest": [
            {"file": str(p.relative_to(ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)}
            for p in sorted(source_files)
        ],
        "coverage": {
            "primary_aoi_area_m2": round(aoi_area, 3),
            "computational_domain_area_m2": round(domain_area, 3),
            "sources": {
                "noaa_enc_depth_areas": {
                    **bath_cov,
                    "primary_fraction": fraction(bath_cov["primary_intersection_m2"], aoi_area),
                    "domain_fraction": fraction(bath_cov["domain_intersection_m2"], domain_area),
                },
                "usgs_3dhp_waterbody": {
                    **water_cov,
                    "primary_fraction": fraction(water_cov["primary_intersection_m2"], aoi_area),
                    "domain_fraction": fraction(water_cov["domain_intersection_m2"], domain_area),
                },
                "usgs_3dhp_flowline": {
                    **flow_cov,
                    "primary_fraction": None,
                    "domain_fraction": None,
                    "union_length_km": round(unary_union(valid_geometries(read_fc(flow))).length / 1000.0, 3),
                    "primary_intersection_length_km": round(unary_union(valid_geometries(read_fc(flow))).intersection(aoi).length / 1000.0, 3),
                    "domain_intersection_length_km": round(unary_union(valid_geometries(read_fc(flow))).intersection(domain).length / 1000.0, 3),
                },
            },
            "bathymetry_attributes": {
                "noaa_depth_area_drval1_native": stats([f.get("properties", {}).get("DRVAL1") for f in read_fc(bath).get("features", [])]),
                "noaa_depth_area_drval2_native": stats([f.get("properties", {}).get("DRVAL2") for f in read_fc(bath).get("features", [])]),
                "noaa_depth_contour_valdco_native": stats(contour_vals),
                "noaa_sounding_z_native": stats(sounding_vals),
                "noaa_sounding_sources": sorted({f.get("properties", {}).get("DSNM") for f in sounding_fc.get("features", [])}),
                "noaa_depth_area_sources": sorted({f.get("properties", {}).get("DSNM") for f in read_fc(bath).get("features", [])}),
            },
        },
        "vertical_datum_matrix": vertical_matrix,
        "source_rights_matrix": rights_matrix,
        "independent_spatial_validation_candidates": candidate_rows,
        "gate_decisions": {
            "authoritative_water_geometry": True,
            "charted_bathymetry_footprint": True,
            "continuous_local_bathymetry": False,
            "common_vertical_reference": False,
            "independent_spatial_flood_validation": False,
            "independent_spatial_validation_leads_identified": sum(1 for r in candidate_rows if r["official_or_research_lead"]),
            "dynamic_model": False,
            "release_status": "research-only; no production conversion or model release",
        },
        "next_actions": [
            "Recover or qualify the exact UNE survey geometry, CRS, control, dates and uncertainty before using the Camp Ellis dune candidate.",
            "Recover official road geometry and municipal/FEMA damage records for New Salt Road and other named road candidates.",
            "Resolve Camp Ellis radar sensor zero against a direct benchmark or survey tie; do not use VDatum zero-to-zero as a sensor tie.",
            "Qualify a continuous local bathymetry surface with common vertical control before any site dynamic model.",
        ],
        "privacy": {
            "drive_ids_emitted": False,
            "signed_urls_emitted": False,
            "credentials_emitted": False,
            "raw_restricted_records_emitted": False,
        },
    }
    out = OUT / "sci-002-gates-qualification.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
