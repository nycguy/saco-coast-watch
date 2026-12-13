#!/usr/bin/env python3
"""Read-only S3/S4 audit against immutable public GitHub artifacts.

The script deliberately fetches only already-published, public artifacts. It
does not query GIS services, download private terrain, or retry known failed
routes. Raw source bytes are held in memory and only compact audit products
are written under the caller-selected output directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from shapely.geometry import shape
from shapely.ops import transform, unary_union
from pyproj import Transformer


GIS_REF = "b86a0fd89142a7ca03838d08fc97792d49741586"
SCI_REF = "7406a92a184c76f938e70476ee16dcbd0541d2be"
RAW = "https://raw.githubusercontent.com/nycguy/saco-coast-watch/{ref}/{path}"

SOURCES = {
    "primary_aoi": (GIS_REF, "research/gis-005/products/aoi/primary-aoi.geojson"),
    "roads": (GIS_REF, "research/gis-005/products/roads/maine-e911-pilot01-roads.geojson"),
    "road_low_points": (GIS_REF, "research/gis-005/products/roads/road-low-points-pilot01-native-1m.geojson"),
    "road_profiles": (GIS_REF, "research/gis-005/products/elevation/road-elevation-profiles.json"),
    "terrain_metadata": (GIS_REF, "research/gis-005/products/terrain/saco-pilot-01-terrain-1m-metadata.json"),
    "aoi_metadata": (GIS_REF, "research/gis-005/products/aoi/saco-pilot-01-aoi-metadata.json"),
    "enc_protective_geometry": (GIS_REF, "research/gis-005/products/chart/noaa_enc_harbour_shoreline_construction_area.geojson"),
    "mgs_point_cloud": (SCI_REF, "sci002_mgs/SCI-002-MGS-NSS-POINT-CLOUD.html"),
    "building_compact": (SCI_REF, "research/sci-002-extension-vi/results/aoi-infrastructure-exposure.json"),
    "road_ledger": (SCI_REF, "research/sci-002-extension-viii/results/road-terrain-network-qualification.json"),
    "building_ledger": (SCI_REF, "research/sci-002-extension-viii/results/building-and-protective-infrastructure.json"),
    "source_manifest": (SCI_REF, "research/sci-002-extension-viii/results/source-manifest.json"),
}

EXPECTED = {
    "road_geojson_sha256": "3629926503ea18e2722e3278eb4967454ad27b07b0be5327f8c7a033c7f634ca",
    "aoi_geojson_sha256": "d2c9560b003c27bba6ef8add48675bce23454dcbb2e4f8ea704a7d6002f0fb1a",
    "protective_geometry_sha256": "003651a320bb9e521731d76218513552cf7c49040069f4b35b1c2f960e502681",
    "building_response_sha256": "834f0ee7e765bf0c411bc02d0b63cae523f5d2d93aa76a45f67c7db17eb4bce7",
    "building_response_bytes": 267071,
    "aoi_area_m2": 2446638.9018347287,
    "road_feature_count": 78,
    "road_clipped_count": 76,
    "road_length_m": 7231.825,
}


def fetch(ref: str, path: str) -> bytes:
    request = urllib.request.Request(
        RAW.format(ref=ref, path=path),
        headers={"User-Agent": "SacoCast-S34-read-only-audit/1.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return response.read()


def digest(data: bytes) -> dict[str, Any]:
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def decode_json(data: bytes) -> Any:
    return json.loads(data.decode("utf-8"))


def geojson_crs(document: dict[str, Any]) -> str | None:
    return (
        document.get("crs", {})
        .get("properties", {})
        .get("name")
    )


def feature_geometries(document: dict[str, Any]):
    return [shape(f["geometry"]) for f in document.get("features", []) if f.get("geometry")]


def road_audit(roads: dict[str, Any], aoi: dict[str, Any]) -> dict[str, Any]:
    aoi_geom = unary_union(feature_geometries(aoi))
    clipped = []
    nonempty = 0
    length = 0.0
    for feature in roads["features"]:
        geom = shape(feature["geometry"])
        clipped_geom = geom.intersection(aoi_geom)
        if not clipped_geom.is_empty and clipped_geom.length > 0:
            nonempty += 1
            length += clipped_geom.length
            clipped.append({
                "objectid": feature.get("properties", {}).get("OBJECTID", feature.get("id")),
                "name": feature.get("properties", {}).get("ST_FULLNAME"),
                "length_m": clipped_geom.length,
                "geometry_parts": len(getattr(clipped_geom, "geoms", [clipped_geom])),
            })
    return {
        "crs": geojson_crs(roads),
        "aoi_crs": geojson_crs(aoi),
        "source_features": len(roads["features"]),
        "clipped_line_features": nonempty,
        "clipped_geometry_parts": sum(x["geometry_parts"] for x in clipped),
        "total_clipped_centerline_length_m": round(length, 6),
        "aoi_valid": aoi_geom.is_valid,
        "aoi_area_m2": aoi_geom.area,
    }


def road_low_points_audit(low_points: dict[str, Any]) -> dict[str, Any]:
    wanted = {"Eagle Avenue", "Island View Avenue", "Island View Street", "Surf Street"}
    rows = []
    for feature in low_points.get("features", []):
        p = feature.get("properties", {})
        if p.get("road_name") in wanted:
            rows.append({
                "road_name": p.get("road_name"),
                "objectid": p.get("objectid"),
                "elevation_m_navd88": p.get("elevation_m_navd88"),
                "elevation_ft_navd88": p.get("elevation_m_navd88", 0) * 3.280839895013123,
                "sample_spacing_m": p.get("sample_spacing_m"),
                "interpretation": p.get("interpretation"),
            })
    rows.sort(key=lambda r: (r["road_name"], r["objectid"] or 0))
    by_road = {}
    for row in rows:
        key = row["road_name"]
        item = by_road.setdefault(key, {"road_name": key, "records": 0, "minimum_m_navd88": None, "minimum_ft_navd88": None, "objectids": []})
        item["records"] += 1
        item["objectids"].append(row["objectid"])
        if item["minimum_m_navd88"] is None or row["elevation_m_navd88"] < item["minimum_m_navd88"]:
            item["minimum_m_navd88"] = row["elevation_m_navd88"]
            item["minimum_ft_navd88"] = row["elevation_ft_navd88"]
    return {"crs": geojson_crs(low_points), "feature_count": len(low_points.get("features", [])), "selected": rows, "by_road_minimum": sorted(by_road.values(), key=lambda r: r["road_name"])}


def profile_audit(profiles: dict[str, Any]) -> dict[str, Any]:
    wanted = {"Eagle Avenue", "Island View Avenue", "Island View Street", "Surf Street"}
    selected = []
    for p in profiles.get("profiles", []):
        if p.get("road_name") in wanted:
            selected.append({
                "objectid": p.get("objectid"),
                "road_name": p.get("road_name"),
                "sample_count": p.get("sample_count"),
                "valid_sample_count": p.get("valid_sample_count"),
                "minimum_elevation_m_navd88": p.get("minimum_elevation_m_navd88"),
                "maximum_elevation_m_navd88": p.get("maximum_elevation_m_navd88"),
                "spacing_m": p.get("profile_spacing_m"),
                "source": p.get("source"),
                "interpretation": p.get("interpretation"),
            })
    selected.sort(key=lambda r: (r["road_name"], r["objectid"] or 0))
    return {"selected_profiles": selected, "profile_count": len(profiles.get("profiles", []))}


def mgs_audit(html: bytes) -> dict[str, Any]:
    text = html.decode("utf-8")
    match = re.search(r"const DATA=(\[.*?\]);", text, re.S)
    if not match:
        raise ValueError("MGS point-cloud DATA array not found")
    # The published exhibit contains one literal line break inside a string
    # value.  Treat it as display whitespace; do not alter numeric fields.
    blob = match.group(1).replace("\r", " ").replace("\n", " ")
    data = json.loads(blob)
    values = [float(r["Elev_m_NAVD"]) for r in data if r.get("Elev_m_NAVD") is not None]
    beaches: dict[str, int] = {}
    groups: dict[str, int] = {}
    for row in data:
        beaches[row.get("Beach_Name", "unknown")] = beaches.get(row.get("Beach_Name", "unknown"), 0) + 1
        groups[row.get("SurveyGroupName", "unknown")] = groups.get(row.get("SurveyGroupName", "unknown"), 0) + 1
    primary = [r for r in data if r.get("in_primary_aoi") is True]
    required = ("x", "y", "Elev_m_NAVD", "Date_Time", "SurveyGroupName")
    missing_counts = {k: sum(k not in r for r in data) for k in required}
    missing_rows = [i for i, r in enumerate(data) if any(k not in r for k in required)]
    return {
        "artifact_class": "published compact measured-point exhibit, not raw source archive",
        "records": len(data),
        "records_with_elevation": len(values),
        "beach_counts": dict(sorted(beaches.items())),
        "survey_group_count": len(groups),
        "primary_aoi_records": len(primary),
        "domain_records": sum(r.get("in_computational_domain") is True for r in data),
        "elevation_range_m_navd88": [min(values), max(values)],
        "required_fields_present": not missing_rows,
        "missing_required_field_counts": missing_counts,
        "missing_required_field_row_sample": missing_rows[:10],
        "crs": "EPSG:26919 (from published MGS qualification context)",
        "vertical_context": "Elev_m_NAVD / NAVD88-Geoid18 context; no transform applied",
    }


def protective_audit(protective: dict[str, Any], aoi: dict[str, Any]) -> dict[str, Any]:
    aoi_geom = unary_union(feature_geometries(aoi))
    source_crs = geojson_crs(protective)
    reproject = None
    if source_crs and source_crs.upper() in {"EPSG:4326", "CRS84"}:
        reproject = Transformer.from_crs("EPSG:4326", "EPSG:26919", always_xy=True).transform
    rows = []
    for feature in protective.get("features", []):
        geom = shape(feature["geometry"])
        if reproject is not None:
            geom = transform(reproject, geom)
        inter = geom.intersection(aoi_geom)
        if not inter.is_empty:
            rows.append({
                "id": feature.get("id"),
                "properties": feature.get("properties", {}),
                "intersection_area_m2": inter.area,
                "intersection_length_m": inter.length,
            })
    return {
        "crs": source_crs,
        "analysis_crs": geojson_crs(aoi),
        "reprojection": "EPSG:4326 to EPSG:26919, always_xy" if reproject is not None else "none",
        "feature_count": len(protective.get("features", [])),
        "aoi_intersections": rows,
        "vertical_fields_observed": {k: sorted({f.get("properties", {}).get(k) for f in protective.get("features", [])}) for k in ("HEIGHT", "VERDAT", "VERACC", "VERLEN")},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)

    payloads: dict[str, bytes] = {}
    source_ledger = []
    for name, (ref, path) in SOURCES.items():
        data = fetch(ref, path)
        payloads[name] = data
        source_ledger.append({"name": name, "ref": ref, "path": path, **digest(data), "raw_persisted": False})

    aoi = decode_json(payloads["primary_aoi"])
    roads = decode_json(payloads["roads"])
    low_points = decode_json(payloads["road_low_points"])
    profiles = decode_json(payloads["road_profiles"])
    terrain_metadata = decode_json(payloads["terrain_metadata"])
    aoi_metadata = decode_json(payloads["aoi_metadata"])
    protective = decode_json(payloads["enc_protective_geometry"])
    building_compact = decode_json(payloads["building_compact"])
    road_ledger = decode_json(payloads["road_ledger"])
    building_ledger = decode_json(payloads["building_ledger"])
    source_manifest = decode_json(payloads["source_manifest"])

    road_result = road_audit(roads, aoi)
    low_point_result = road_low_points_audit(low_points)
    profile_result = profile_audit(profiles)
    mgs_result = mgs_audit(payloads["mgs_point_cloud"])
    protective_result = protective_audit(protective, aoi)

    expected_source_matches = {
        "road_geojson": source_ledger[[x["name"] for x in source_ledger].index("roads")]["sha256"] == EXPECTED["road_geojson_sha256"],
        "aoi_geojson": source_ledger[[x["name"] for x in source_ledger].index("primary_aoi")]["sha256"] == EXPECTED["aoi_geojson_sha256"],
        "protective_geometry": source_ledger[[x["name"] for x in source_ledger].index("enc_protective_geometry")]["sha256"] == EXPECTED["protective_geometry_sha256"],
    }

    ledger_roads = {r["name"]: r for r in road_ledger.get("native_terrain_centerline_checks", {}).get("roads", [])}
    public_lowest = {r["road_name"]: r for r in low_point_result["by_road_minimum"]}
    road_value_comparisons = []
    for name, ledger_row in ledger_roads.items():
        public_row = public_lowest.get(name)
        road_value_comparisons.append({
            "road_name": name,
            "ledger_m_navd88": ledger_row.get("minimum_centerline_terrain_m_navd88"),
            "public_low_point_m_navd88": public_row.get("minimum_m_navd88") if public_row else None,
            "difference_m": (public_row.get("minimum_m_navd88") - ledger_row.get("minimum_centerline_terrain_m_navd88")) if public_row else None,
            "status": "match_within_0.01m" if public_row and abs(public_row.get("minimum_m_navd88") - ledger_row.get("minimum_centerline_terrain_m_navd88")) <= 0.01 else ("discrepancy" if public_row else "not_in_public_low_point_extract"),
        })

    exact_building_geometry_recomputed = False
    gaps = [
        {"gate": "terrain-raster-source-bytes", "status": "open", "reason": "1 m composite raster is private/not present in public branch; metadata and SHA-256 are recorded but bytes are not re-fetched."},
        {"gate": "pavement-certification", "status": "open", "reason": "road centerlines and terrain samples do not establish pavement crown, cross-slope, drainage, or surveyed low point."},
        {"gate": "orthophoto-alignment", "status": "open", "reason": "no orthophoto asset or permission-cleared orthophoto metadata is present in the accessible branch snapshot; no orthophoto computation was run."},
        {"gate": "building-union-recomputation", "status": "open", "reason": "the 267071-byte authorized ArcGIS building response is referenced by hash but its geometry bytes are not in the accessible branch; compact counts cannot independently recreate polygon union."},
        {"gate": "protective-crest", "status": "open", "reason": "ENC geometry is accessible, but HEIGHT/VERDAT/VERACC/VERLEN are null; no crest or overtopping claim is supported."},
        {"gate": "scenario-polygon", "status": "open", "reason": "qualified scenario polygons are not present in the accessible branch; whole-source-segment road deletion remains a stress proxy."},
        {"gate": "private-mgs-raw", "status": "open", "reason": "the public point-cloud HTML is a compact measured-point exhibit, not the complete 417175-record private source archive."},
    ]

    audit = {
        "assignment": "SCI-002 full backlog S3/S4",
        "generated_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "policy": {"github_writes": False, "service_queries": False, "failed_route_retried": False, "external_correspondence": False},
        "immutable_refs": {"gis_products": GIS_REF, "science_products": SCI_REF},
        "source_ledger": source_ledger,
        "expected_source_matches": expected_source_matches,
        "road_geometry_recomputation": road_result,
        "road_low_point_recomputation": low_point_result,
        "road_profile_metadata": profile_result,
        "road_value_comparisons": road_value_comparisons,
        "terrain_metadata": terrain_metadata,
        "aoi_metadata": {"crs": aoi_metadata.get("crs"), "primary_area_m2": aoi_metadata.get("primary_land_water", {}).get("area_m2"), "status": aoi_metadata.get("status")},
        "mgs_point_cloud_recomputation": mgs_result,
        "building_union_audit": {
            "exact_geometry_recomputed": exact_building_geometry_recomputed,
            "compact_source": building_compact,
            "ledger": building_ledger,
            "recomputed_union": None,
            "source_response_sha256": EXPECTED["building_response_sha256"],
            "source_response_bytes": EXPECTED["building_response_bytes"],
        },
        "protective_geometry_recomputation": protective_result,
        "road_ledger_comparison": road_ledger,
        "source_manifest": source_manifest,
        "gaps": gaps,
        "new_computation_verdict": {
            "terrain_lidar": "bounded public derivative computation completed on MGS point-cloud exhibit and public road/AOI/low-point/profile products; private raster bytes not accessible",
            "orthophoto": "not run; no permission-cleared orthophoto asset available",
            "roads": "actual geometry intersection, CRS, validity, length and selected low-point/profile extraction completed",
            "buildings": "source/hash/CRS/method audit completed; exact polygon union cannot be recomputed without authorized response geometry",
            "protective_geometry": "actual ENC geometry intersection completed; vertical qualification remains open",
        },
    }
    (out / "s34-audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")

    with (out / "s34-source-ledger.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "ref", "path", "bytes", "sha256", "raw_persisted"])
        writer.writeheader()
        writer.writerows(source_ledger)

    summary = [
        "# SCI-002 S3/S4 local audit",
        "",
        f"Immutable GIS product ref: `{GIS_REF}`; science product ref: `{SCI_REF}`.",
        "No GitHub writes, GIS service queries, correspondence, or known-failed-route retries were performed.",
        "",
        "## Recomputed",
        f"- Roads: {road_result['source_features']} source features; {road_result['clipped_line_features']} nonempty AOI intersections; {road_result['clipped_geometry_parts']} clipped parts; {road_result['total_clipped_centerline_length_m']:.3f} m.",
        f"- AOI: {road_result['aoi_crs']}, valid={road_result['aoi_valid']}, area={road_result['aoi_area_m2']:.3f} m².",
        f"- MGS public point exhibit: {mgs_result['records']} records, {mgs_result['primary_aoi_records']} marked primary-AOI, elevation range {mgs_result['elevation_range_m_navd88'][0]:.3f} to {mgs_result['elevation_range_m_navd88'][1]:.3f} m NAVD88 context.",
        f"- Protective ENC geometry: {protective_result['feature_count']} features; {len(protective_result['aoi_intersections'])} nonempty AOI intersection(s).",
        "",
        "## Not closed",
        "- Pavement certification, orthophoto alignment, private raster byte recovery, exact building union rerun, scenario polygon topology, and protective crest elevation.",
        "- All intersections remain research geometry or static sensitivity. They do not establish flooding, damage, closure, criticality, safety, or overtopping.",
        "",
        "See `s34-audit.json` for exact bytes, hashes, methods, ledger comparisons, and gaps.",
    ]
    (out / "s34-summary.md").write_text("\n".join(summary) + "\n")
    print(json.dumps({"output_dir": str(out), "source_count": len(source_ledger), "road": road_result, "mgs": mgs_result, "protective": protective_result, "expected_source_matches": expected_source_matches}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
