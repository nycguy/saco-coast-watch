#!/usr/bin/env python3
"""Acquire and qualify the public Maine Geological Survey NSS point service.

The acquisition deliberately preserves raw ArcGIS JSON response bodies.  It
retrieves the complete Camp Ellis and Saco beach groups, then retrieves other
records intersecting the exact GIS-005 computational-domain envelope and
filters them against the published primary AOI locally.  No raster or
continuous surface is produced.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import sys
import tarfile
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


SERVICE = "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_NSS_Bathymetric_Elevation/FeatureServer/0"
QUERY = SERVICE + "/query"
RAW_PRIMARY_AOI = "https://raw.githubusercontent.com/nycguy/saco-coast-watch/implementation/coastal-platform-campaign-6/research/gis-005/products/aoi/primary-aoi.geojson"
RAW_DOMAIN_AOI = "https://raw.githubusercontent.com/nycguy/saco-coast-watch/implementation/coastal-platform-campaign-6/research/gis-005/products/aoi/computational-domain.geojson"
# ArcGIS accepts 2000 result records.  Offset pagination is used with an
# explicit OBJECTID order, avoiding oversized objectIds query strings.
RECORD_PAGE = 2000
MAX_RETRIES = 5


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def get_bytes(url: str, *, timeout: int = 60) -> tuple[bytes, int]:
    last = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "SacoCast-SCI-002-MGS-NSS/1.0 (research acquisition)"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read(), response.status
        except Exception as exc:  # pragma: no cover - network-specific
            last = exc
            if attempt + 1 < MAX_RETRIES:
                time.sleep(2**attempt)
    raise RuntimeError(f"GET failed after {MAX_RETRIES} attempts: {url}: {last}")


def json_request(params: dict[str, object]) -> tuple[bytes, dict]:
    query = urllib.parse.urlencode(params, doseq=True)
    body, status = get_bytes(f"{QUERY}?{query}")
    parsed = json.loads(body)
    if "error" in parsed:
        raise RuntimeError(json.dumps(parsed["error"], sort_keys=True))
    return body, {"http_status": status, "sha256": sha256_bytes(body), "url": f"{QUERY}?{query}"}


def fetch_geojson(url: str, destination: Path) -> dict:
    body, status = get_bytes(url)
    if status != 200:
        raise RuntimeError(f"AOI request returned HTTP {status}")
    destination.write_bytes(body)
    return {"url": url, "http_status": status, "bytes": len(body), "sha256": sha256_bytes(body)}


def point_in_ring(x: float, y: float, ring: list[list[float]]) -> bool:
    inside = False
    j = len(ring) - 1
    for i, current in enumerate(ring):
        xi, yi = current[0], current[1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-30) + xi):
            inside = not inside
        j = i
    return inside


def point_in_feature(x: float, y: float, feature: dict) -> bool:
    geometry = feature["geometry"]
    if geometry["type"] == "Polygon":
        rings = geometry["coordinates"]
        return bool(rings) and point_in_ring(x, y, rings[0]) and not any(point_in_ring(x, y, r) for r in rings[1:])
    if geometry["type"] == "MultiPolygon":
        return any(point_in_feature(x, y, {"geometry": {"type": "Polygon", "coordinates": p}}) for p in geometry["coordinates"])
    raise ValueError(f"Unsupported AOI geometry: {geometry['type']}")


def bounds_of_feature(feature: dict) -> tuple[float, float, float, float]:
    coords = feature["geometry"]["coordinates"]
    points: list[list[float]] = []
    def walk(value):
        if isinstance(value, list) and value and isinstance(value[0], (int, float)):
            points.append(value)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(coords)
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def layer_metadata(root: Path) -> tuple[dict, dict]:
    body, info = get_json_raw(f"{SERVICE}?f=json")
    (root / "raw" / "layer-metadata.json").write_bytes(body)
    return json.loads(body), info


def get_json_raw(url: str) -> tuple[bytes, dict]:
    body, status = get_bytes(url)
    if status != 200:
        raise RuntimeError(f"HTTP {status}: {url}")
    return body, {"url": url, "http_status": status, "bytes": len(body), "sha256": sha256_bytes(body)}


def retrieve_ids(where: str, *, geometry: str | None = None, root: Path, label: str) -> tuple[list[int], dict]:
    params: dict[str, object] = {
        "where": where,
        "returnIdsOnly": "true",
        "orderByFields": "OBJECTID ASC",
        "f": "json",
    }
    if geometry:
        params.update({
            "geometry": geometry,
            "geometryType": "esriGeometryEnvelope",
            "inSR": "26919",
            "spatialRel": "esriSpatialRelIntersects",
        })
    body, info = json_request(params)
    (root / "raw" / f"ids-{label}.json").write_bytes(body)
    parsed = json.loads(body)
    ids = sorted({int(v) for v in parsed.get("objectIds", [])})
    if not ids:
        raise RuntimeError(f"No object IDs returned for {label}: {where}")
    info.update({"label": label, "where": where, "count": len(ids), "min_objectid": ids[0], "max_objectid": ids[-1]})
    return ids, info


def write_page(root: Path, label: str, page_number: int, ids: list[int], body: bytes, info: dict) -> None:
    page = root / "raw" / "pages" / label
    page.mkdir(parents=True, exist_ok=True)
    filename = page / f"{page_number:05d}.json"
    filename.write_bytes(body)
    info.update({"label": label, "page": page_number, "object_ids": ids, "bytes": len(body), "sha256": sha256_bytes(body), "path": str(filename.relative_to(root))})


def retrieve_pages(root: Path, label: str, ids: list[int], manifest: list[dict], *, where: str, geometry: str | None = None) -> list[dict]:
    pages = []
    for page_number, start in enumerate(range(0, len(ids), RECORD_PAGE), start=1):
        batch = ids[start : start + RECORD_PAGE]
        params: dict[str, object] = {
            "where": where,
            "outFields": "*",
            "returnGeometry": "true",
            "outSR": "26919",
            "resultOffset": start,
            "resultRecordCount": len(batch),
            "orderByFields": "OBJECTID ASC",
            "f": "json",
        }
        if geometry:
            params.update({"geometry": geometry, "geometryType": "esriGeometryEnvelope", "inSR": "26919", "spatialRel": "esriSpatialRelIntersects"})
        body, info = json_request(params)
        parsed = json.loads(body)
        returned = [int(f["attributes"]["OBJECTID"]) for f in parsed.get("features", [])]
        if returned != batch:
            missing = sorted(set(batch) - set(returned))
            extra = sorted(set(returned) - set(batch))
            raise RuntimeError(f"Page omission for {label} page {page_number}: missing={missing[:5]} extra={extra[:5]}")
        write_page(root, label, page_number, batch, body, info)
        pages.append(info)
        manifest.append(info)
        if page_number % 10 == 0 or page_number == 1 or page_number == math.ceil(len(ids) / RECORD_PAGE):
            print(f"{label}: page {page_number}/{math.ceil(len(ids) / RECORD_PAGE)} ({start + len(batch)}/{len(ids)})", flush=True)
    return pages


def iter_features(root: Path):
    for path in sorted((root / "raw" / "pages").glob("*/*.json")):
        for feature in json.loads(path.read_bytes()).get("features", []):
            feature["_source_page"] = str(path.relative_to(root))
            yield feature


def parse_time(value) -> str | None:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    return str(value)


def feature_record(feature: dict, primary: dict, domain: dict) -> dict:
    attrs = feature.get("attributes", {})
    geometry = feature.get("geometry") or {}
    x = geometry.get("x", attrs.get("Easting"))
    y = geometry.get("y", attrs.get("Northing"))
    x = float(x) if x is not None else None
    y = float(y) if y is not None else None
    return {
        "OBJECTID": attrs.get("OBJECTID"),
        "Point": attrs.get("Point"),
        "Beach_Name": attrs.get("Beach_Name"),
        "Date_Time": parse_time(attrs.get("Date_Time")),
        "Easting": attrs.get("Easting"),
        "Northing": attrs.get("Northing"),
        "Latitude": attrs.get("Latitude"),
        "Longitude": attrs.get("Longitude"),
        "Elev_m_NAVD": attrs.get("Elev_m_NAVD"),
        "SurveyGroupName": attrs.get("SurveyGroupName"),
        "x": x,
        "y": y,
        "in_primary_aoi": x is not None and y is not None and point_in_feature(x, y, primary),
        "in_computational_domain": x is not None and y is not None and point_in_feature(x, y, domain),
        "source_page": feature.get("_source_page"),
    }


def summarize(records: list[dict], root: Path) -> dict:
    by_beach = defaultdict(list)
    for record in records:
        by_beach[record.get("Beach_Name") or "<missing>"].append(record)
    summary = {
        "record_count": len(records),
        "unique_objectids": len({r.get("OBJECTID") for r in records}),
        "duplicate_objectids": len(records) - len({r.get("OBJECTID") for r in records}),
        "missing_geometry": sum(r["x"] is None or r["y"] is None for r in records),
        "missing_elevation": sum(r.get("Elev_m_NAVD") is None for r in records),
        "missing_datetime": sum(r.get("Date_Time") is None for r in records),
        "geometry_attribute_mismatches": 0,
        "primary_aoi_count": sum(r["in_primary_aoi"] for r in records),
        "computational_domain_count": sum(r["in_computational_domain"] for r in records),
        "beaches": {},
    }
    for r in records:
        if r["x"] is not None and r.get("Easting") is not None and abs(r["x"] - float(r["Easting"])) > 0.01:
            summary["geometry_attribute_mismatches"] += 1
        if r["y"] is not None and r.get("Northing") is not None and abs(r["y"] - float(r["Northing"])) > 0.01:
            summary["geometry_attribute_mismatches"] += 1
    for beach, rows in sorted(by_beach.items()):
        elevations = [float(r["Elev_m_NAVD"]) for r in rows if r.get("Elev_m_NAVD") is not None]
        dates = [r["Date_Time"] for r in rows if r.get("Date_Time")]
        groups = sorted({r.get("SurveyGroupName") for r in rows if r.get("SurveyGroupName")})
        summary["beaches"][beach] = {
            "count": len(rows),
            "primary_aoi_count": sum(r["in_primary_aoi"] for r in rows),
            "computational_domain_count": sum(r["in_computational_domain"] for r in rows),
            "date_min_utc": min(dates) if dates else None,
            "date_max_utc": max(dates) if dates else None,
            "survey_groups": groups,
            "elevation_min_m": min(elevations) if elevations else None,
            "elevation_max_m": max(elevations) if elevations else None,
            "elevation_median_m": statistics.median(elevations) if elevations else None,
        }
    (root / "derived" / "coverage-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return summary


def seabed_change_screen(records: list[dict], root: Path) -> dict:
    """Produce a descriptive same-cell multi-year screen, not a change claim."""
    cells = defaultdict(lambda: defaultdict(list))
    for r in records:
        if r.get("Beach_Name") not in {"Camp Ellis", "Saco"} or not r.get("x") or not r.get("y"):
            continue
        if r.get("Elev_m_NAVD") is None or not r.get("Date_Time"):
            continue
        try:
            year = int(str(r["Date_Time"])[0:4])
        except ValueError:
            continue
        key = (r["Beach_Name"], int(float(r["x"]) // 10), int(float(r["y"]) // 10))
        cells[key][year].append(float(r["Elev_m_NAVD"]))
    candidates = []
    for (beach, gx, gy), years in cells.items():
        eligible = {y: statistics.median(vals) for y, vals in years.items() if len(vals) >= 3}
        if len(eligible) < 2:
            continue
        first, last = min(eligible), max(eligible)
        candidates.append({
            "Beach_Name": beach,
            "grid_10m_epsg26919": [gx, gy],
            "first_year": first,
            "last_year": last,
            "first_median_m_NAVD88": eligible[first],
            "last_median_m_NAVD88": eligible[last],
            "delta_m": eligible[last] - eligible[first],
            "samples_by_year": {str(y): len(years[y]) for y in sorted(eligible)},
        })
    deltas = [r["delta_m"] for r in candidates]
    result = {
        "method": "10 m same-cell median comparison, minimum three records per year",
        "vertical_reference": "MGS Elev_m_NAVD, treated as NAVD88/Geoid18B context per source FAQ; no datum transform",
        "candidate_cell_count": len(candidates),
        "delta_min_m": min(deltas) if deltas else None,
        "delta_max_m": max(deltas) if deltas else None,
        "delta_median_m": statistics.median(deltas) if deltas else None,
        "interpretation": "Descriptive survey-overlap screen only. No MGS survey-specific error budget or stable seabed-change threshold was available; deltas are not qualified geomorphic change.",
        "candidates": candidates,
    }
    (root / "derived" / "seabed-change-screen.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def make_point_cloud(records: list[dict], root: Path, max_points: int = 24000) -> None:
    selected = [r for r in records if r.get("x") is not None and r.get("y") is not None and r.get("Elev_m_NAVD") is not None]
    selected.sort(key=lambda r: (r.get("Beach_Name") or "", r.get("Date_Time") or "", r.get("OBJECTID") or 0))
    step = max(1, math.ceil(len(selected) / max_points))
    points = [{k: r[k] for k in ("x", "y", "Elev_m_NAVD", "Beach_Name", "Date_Time", "SurveyGroupName", "in_primary_aoi", "in_computational_domain")} for r in selected[::step]]
    meta = {
        "point_count_source": len(selected),
        "point_count_visualized": len(points),
        "sampling": f"deterministic stride {step}; sorted by beach, timestamp, OBJECTID",
        "horizontal_crs": "EPSG:26919",
        "vertical_reference": "Elev_m_NAVD; NAVD88/Geoid18B source context, no transform",
        "caveat": "Point cloud only. Unsurveyed gaps remain empty; this is not a continuous seabed or flood surface.",
    }
    html = """<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>SacoCast SCI-002 MGS NSS Point Cloud</title><style>body{font-family:system-ui,sans-serif;background:#07111e;color:#eaf2ff;margin:0}main{max-width:1200px;margin:auto;padding:16px}canvas{width:100%;height:70vh;background:#0b1e32;border:1px solid #38516d;border-radius:8px;touch-action:none}label{margin-right:14px}small{color:#b8c8d8}.warn{color:#ffd166}.legend{display:inline-block;margin:8px 12px 0 0}</style></head><body><main><h1>Saco Bay MGS Nearshore Point Cloud</h1><p class='warn'>Research exhibit only: points are measured survey records. Empty areas are unsurveyed, not zero depth. No continuous surface, datum merge, or flood prediction is shown.</p><p><label>Beach <select id='beach'><option value='all'>All</option><option>Camp Ellis</option><option>Saco</option></select></label><label>Year <select id='year'><option value='all'>All</option></select></label><button id='reset'>Reset View</button></p><canvas id='view'></canvas><p id='readout'></p><small id='meta'></small></main><script>
const DATA=__DATA__;const META=__META__;const c=document.getElementById('view'),ctx=c.getContext('2d');let yaw=0.35,pitch=0.75,scale=1,drag=null;const years=[...new Set(DATA.map(p=>(p.Date_Time||'').slice(0,4)).filter(Boolean))].sort();for(const y of years){const o=document.createElement('option');o.textContent=y;o.value=y;document.getElementById('year').append(o)}document.getElementById('meta').textContent=JSON.stringify(META);function resize(){const d=devicePixelRatio||1;c.width=c.clientWidth*d;c.height=c.clientHeight*d;ctx.setTransform(d,0,0,d,0,0);draw()}function color(z,min,max){const t=Math.max(0,Math.min(1,(z-min)/(max-min||1)));const h=235-235*t;return `hsl(${h} 85% 58%)`}function draw(){const W=c.clientWidth,H=c.clientHeight;ctx.clearRect(0,0,W,H);const beach=document.getElementById('beach').value,year=document.getElementById('year').value;const a=DATA.filter(p=>(beach==='all'||p.Beach_Name===beach)&&(year==='all'||(p.Date_Time||'').slice(0,4)===year));if(!a.length){document.getElementById('readout').textContent='No points match the filters';return}let xs=a.map(p=>p.x),ys=a.map(p=>p.y),zs=a.map(p=>p.Elev_m_NAVD);let xmin=Math.min(...xs),xmax=Math.max(...xs),ymin=Math.min(...ys),ymax=Math.max(...ys),zmin=Math.min(...zs),zmax=Math.max(...zs);let cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;let projected=[];for(const p of a){let x=(p.x-cx),y=(p.y-cy),z=(p.Elev_m_NAVD-(zmin+zmax)/2)*12;let xr=x*Math.cos(yaw)-y*Math.sin(yaw),yr=x*Math.sin(yaw)+y*Math.cos(yaw);let yp=yr*Math.cos(pitch)-z*Math.sin(pitch),zp=yr*Math.sin(pitch)+z*Math.cos(pitch);projected.push({p,x:xr,y:yp,z:zp})}let span=Math.max(xmax-xmin,ymax-ymin),s=Math.min(W,H)*0.72/span*scale;projected.sort((a,b)=>a.z-b.z);for(const q of projected){let sx=W/2+q.x*s,sy=H/2-q.y*s;let r=2.1+(q.p.in_primary_aoi?1.1:0);ctx.fillStyle=color(q.p.Elev_m_NAVD,zmin,zmax);ctx.globalAlpha=.75;ctx.beginPath();ctx.arc(sx,sy,r,0,Math.PI*2);ctx.fill()}ctx.globalAlpha=1;document.getElementById('readout').textContent=`${a.length.toLocaleString()} displayed points | Elevation ${zmin.toFixed(2)} to ${zmax.toFixed(2)} m | Horizontal EPSG:26919 | Vertical: source Elev_m_NAVD`;}
document.getElementById('beach').onchange=draw;document.getElementById('year').onchange=draw;document.getElementById('reset').onclick=()=>{yaw=.35;pitch=.75;scale=1;draw()};c.onpointerdown=e=>{drag=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId)};c.onpointermove=e=>{if(!drag)return;yaw+=(e.clientX-drag[0])*.006;pitch+=(e.clientY-drag[1])*.006;drag=[e.clientX,e.clientY];draw()};c.onpointerup=()=>drag=null;c.onwheel=e=>{e.preventDefault();scale*=e.deltaY<0?1.08:.92;draw()};addEventListener('resize',resize);resize();</script></body></html>"""
    html = html.replace("__DATA__", json.dumps(points, separators=(",", ":"))).replace("__META__", json.dumps(meta, separators=(",", ":")))
    (root / "derived" / "saco-bay-mgs-point-cloud.html").write_text(html)


def archive(root: Path) -> dict:
    archive_path = root.parent / f"{root.name}.tar.gz"
    with tarfile.open(archive_path, "w:gz", compresslevel=6) as tf:
        for path in sorted(root.rglob("*")):
            if path.is_file():
                tf.add(path, arcname=path.relative_to(root.parent), recursive=False)
    return {"path": str(archive_path), "bytes": archive_path.stat().st_size, "sha256": sha256_bytes(archive_path.read_bytes())}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="sci002_mgs/mgs-nss-acquisition")
    parser.add_argument("--skip-archive", action="store_true")
    args = parser.parse_args()
    root = Path(args.output)
    (root / "raw" / "pages").mkdir(parents=True, exist_ok=True)
    (root / "derived").mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    metadata, metadata_info = layer_metadata(root)
    primary_meta = fetch_geojson(RAW_PRIMARY_AOI, root / "raw" / "primary-aoi.geojson")
    domain_meta = fetch_geojson(RAW_DOMAIN_AOI, root / "raw" / "computational-domain.geojson")
    primary = json.loads((root / "raw" / "primary-aoi.geojson").read_bytes())["features"][0]
    domain = json.loads((root / "raw" / "computational-domain.geojson").read_bytes())["features"][0]
    domain_bounds = bounds_of_feature(domain)
    envelope = ",".join(f"{v:.6f}" for v in domain_bounds)
    manifests = []
    camp_ids, camp_info = retrieve_ids("Beach_Name='Camp Ellis'", root=root, label="camp-ellis")
    saco_ids, saco_info = retrieve_ids("Beach_Name='Saco'", root=root, label="saco")
    other_ids, other_info = retrieve_ids("Beach_Name NOT IN ('Camp Ellis','Saco')", geometry=envelope, root=root, label="domain-other")
    for info in (camp_info, saco_info, other_info):
        manifests.append(info)
    retrieve_pages(root, "camp-ellis", camp_ids, manifests, where="Beach_Name='Camp Ellis'")
    retrieve_pages(root, "saco", saco_ids, manifests, where="Beach_Name='Saco'")
    retrieve_pages(root, "domain-other", other_ids, manifests, where="Beach_Name NOT IN ('Camp Ellis','Saco')", geometry=envelope)
    records = [feature_record(f, primary, domain) for f in iter_features(root)]
    with (root / "derived" / "mgs-nss-records.jsonl").open("w") as fh:
        for record in records:
            fh.write(json.dumps(record, separators=(",", ":")) + "\n")
    summary = summarize(records, root)
    change = seabed_change_screen(records, root)
    make_point_cloud(records, root)
    finished = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    acquisition = {
        "schema_version": 2,
        "assignment_id": "SCI-002",
        "source": {"service_url": SERVICE, "query_url": QUERY, "layer_name": metadata.get("name"), "layer_object_id_field": metadata.get("objectIdField"), "max_record_count": metadata.get("maxRecordCount"), "metadata_sha256": metadata_info["sha256"]},
        "started_at_utc": started,
        "finished_at_utc": finished,
        "retrieval_plan": {"Camp Ellis": "complete Beach_Name group", "Saco": "complete Beach_Name group", "domain_other": "complete object-ID set intersecting exact computational-domain envelope, then locally qualified against primary AOI"},
        "aoi": {"primary": primary_meta, "computational_domain": domain_meta, "domain_bounds_epsg26919": domain_bounds, "geometry_source": "public GIS-005 compact derivative; research geometry, not legal shoreline"},
        "request_sets": manifests,
        "summary": summary,
        "seabed_change_screen": {k: v for k, v in change.items() if k != "candidates"},
        "qualification": {"maturity": "structurally_validated_public_source", "rights": "publicly queryable; redistribution and derived-use terms remain source-specific", "horizontal_crs": "EPSG:26919", "vertical_reference": "Elev_m_NAVD, NAVD88/Geoid18B context per MGS FAQ; no transformation", "continuous_surface": False, "model_ready": False, "change_analysis_status": "descriptive_same_cell_screen_only", "release_eligibility": "private research handoff and source qualification; not production"},
        "raw_response_count": len(manifests),
        "raw_pages": sum(1 for _ in (root / "raw" / "pages").glob("*/*.json")),
    }
    (root / "acquisition-manifest.json").write_text(json.dumps(acquisition, indent=2, sort_keys=True) + "\n")
    if not args.skip_archive:
        print(json.dumps({"summary": summary, "archive": archive(root)}, indent=2))
    else:
        print(json.dumps({"summary": summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
