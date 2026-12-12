#!/usr/bin/env python3
"""Acquire Phase IV vertical-datum evidence and current forcing metadata.

This script retrieves current authoritative metadata and modelled datum
crosswalks for research qualification.  It does not convert ENC depths,
USGS observations, or production application data.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from pyproj import Transformer
from shapely.geometry import shape


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original" / "phase4" / "vertical"
METADATA = ROOT / "metadata"
PROCESSED = ROOT / "processed" / "phase4"
ORIGINAL.mkdir(parents=True, exist_ok=True)
METADATA.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

USER_AGENT = "SacoCast-GIS-004/1.0 (research; no production access)"
WGS84 = Transformer.from_crs("EPSG:26919", "EPSG:4326", always_xy=True).transform


def fetch_bytes(url: str, *, accept: str = "application/json") -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urlopen(request, timeout=90) as response:
        return response.read()


def fetch_json(url: str) -> dict:
    return json.loads(fetch_bytes(url).decode("utf-8"))


def write_bytes(path: Path, payload: bytes) -> dict:
    path.write_bytes(payload)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def write_json(path: Path, value: object) -> dict:
    payload = (json.dumps(value, indent=2) + "\n").encode("utf-8")
    return write_bytes(path, payload)


def vdatum_url(lon: float, lat: float) -> str:
    params = {
        "s_x": f"{lon:.8f}",
        "s_y": f"{lat:.8f}",
        "s_z": "0.0",
        "s_h_frame": "NAD83_2011",
        "s_v_frame": "NAVD88",
        "s_v_unit": "m",
        "s_v_geoid": "geoid18",
        "t_v_frame": "MLLW",
    }
    return "https://vdatum.noaa.gov/vdatumweb/api/convert?" + urlencode(params)


def main() -> None:
    retrieved_at = datetime.now(timezone.utc).isoformat()
    primary = json.loads((ROOT / "processed/aoi/saco-pilot-01-primary-aoi.geojson").read_text())
    domain = json.loads((ROOT / "processed/aoi/saco-pilot-01-computational-domain.geojson").read_text())
    primary_geom = shape(primary["features"][0]["geometry"])
    domain_geom = shape(domain["features"][0]["geometry"])
    p_bounds = primary_geom.bounds
    d_centroid = WGS84(domain_geom.centroid.x, domain_geom.centroid.y)
    p_centroid = WGS84(primary_geom.centroid.x, primary_geom.centroid.y)
    sample_points = {
        "camp_ellis_usgs_gage": (-70.38170000, 43.46162778),
        "primary_centroid": p_centroid,
        "primary_southwest": WGS84(p_bounds[0], p_bounds[1]),
        "primary_southeast": WGS84(p_bounds[2], p_bounds[1]),
        "primary_northwest": WGS84(p_bounds[0], p_bounds[3]),
        "primary_northeast": WGS84(p_bounds[2], p_bounds[3]),
        "domain_centroid": d_centroid,
    }

    files = {}
    stations = {}
    for station in ("8418606", "8418150"):
        station_base = f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{station}"
        for suffix in (".json", "/datums.json", "/benchmarks.json"):
            url = station_base + suffix
            payload = fetch_bytes(url)
            files[f"noaa_coops_{station}{suffix.replace('/', '_')}"] = write_bytes(
                ORIGINAL / f"noaa_coops_{station}{suffix.replace('/', '_')}", payload
            )
            stations.setdefault(station, {})[suffix] = json.loads(payload.decode("utf-8"))

    usgs_iv_url = "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=432742070225401&parameterCd=00065&siteStatus=all"
    usgs_iv_payload = fetch_bytes(usgs_iv_url)
    files["usgs_camp_ellis_instantaneous"] = write_bytes(ORIGINAL / "usgs_camp_ellis-instantaneous.json", usgs_iv_payload)
    usgs_site_url = "https://waterservices.usgs.gov/nwis/site/?format=rdb&sites=432742070225401"
    usgs_site_payload = fetch_bytes(usgs_site_url, accept="text/tab-separated-values")
    files["usgs_camp_ellis_site"] = write_bytes(ORIGINAL / "usgs_camp_ellis-site.rdb", usgs_site_payload)

    vdatum = {}
    for name, (lon, lat) in sample_points.items():
        url = vdatum_url(lon, lat)
        response = fetch_json(url)
        vdatum[name] = {"request_url": url, "longitude": lon, "latitude": lat, "response": response}
        files[f"vdatum_{name}"] = write_json(ORIGINAL / f"vdatum_{name}.json", {"request_url": url, "response": response})

    rr9_url = "https://api.weather.gov/products/types/RR9/locations/GYX/latest"
    rr9_payload = fetch_bytes(rr9_url)
    rr9 = json.loads(rr9_payload.decode("utf-8"))
    files["nws_gyx_rr9_latest"] = write_bytes(ORIGINAL / "nws_gyx_rr9_latest.json", rr9_payload)

    source_manifest = {
        "assignment_id": "GIS-004",
        "retrieved_at_utc": retrieved_at,
        "qualification_scope": "Current authoritative datum metadata, USGS Camp Ellis observation metadata, NOAA VDatum modelled crosswalks, and NWS GYX RR9 forcing evidence.",
        "noaa_coops_stations": {
            "8418606": "Saco River at Camp Ellis reference station metadata, datums and benchmarks",
            "8418150": "Portland reference station metadata, datums and benchmarks",
        },
        "usgs_camp_ellis": {
            "site": "432742070225401",
            "parameter": "00065",
            "published_method_context": "Gage height, feet [Feet above NAVD88, radar]",
        },
        "vdatum": {
            "source_frame": "NAD83_2011 geographic / NAVD88 height / Geoid18",
            "target_vertical_frame": "MLLW height",
            "interpretation": "Modelled zero-to-zero crosswalk values are evidence of a possible vertical relationship, not proof of the Camp Ellis radar sensor zero or a production conversion rule.",
            "samples": vdatum,
        },
        "nws_rr9": {
            "office": rr9.get("issuingOffice"),
            "product_id": rr9.get("id"),
            "issuance_time": rr9.get("issuanceTime"),
            "product_url": rr9.get("@id"),
            "interpretation": "Current forecast forcing evidence only; not used to calibrate or run a hydrodynamic model in this assignment.",
        },
        "files": files,
    }
    write_json(METADATA / "phase4-vertical-datum.json", source_manifest)

    vdatum_values = [
        item["response"]
        for item in vdatum.values()
        if item["response"].get("t_z") not in (None, "", "-999999")
    ]
    vdatum_unavailable = [
        {"sample": name, "response": item["response"]}
        for name, item in vdatum.items()
        if item["response"].get("t_z") in (None, "", "-999999")
    ]
    result = {
        "assignment_id": "GIS-004",
        "retrieved_at_utc": retrieved_at,
        "usgs_camp_ellis": {
            "site_no": "432742070225401",
            "parameter": "00065",
            "native_reference_reported_by_usgs": "Feet above NAVD88, radar",
            "observation_archive": files["usgs_camp_ellis_instantaneous"],
        },
        "noaa_coops": {
            "camp_ellis_station": "8418606",
            "portland_station": "8418150",
            "datum_and_benchmark_metadata_archived": True,
        },
        "vdatum_crosswalk": {
            "sample_count": len(vdatum_values),
            "target_frame": "MLLW",
            "modelled_mllw_zero_elevation_in_navd88_m": {
                "minimum": min(float(item["t_z"]) for item in vdatum_values),
                "maximum": max(float(item["t_z"]) for item in vdatum_values),
                "mean": sum(float(item["t_z"]) for item in vdatum_values) / len(vdatum_values),
            },
            "reported_uncertainty_m": {
                "minimum": min(float(item["uncertainty"]) for item in vdatum_values if item.get("uncertainty") not in (None, "")),
                "maximum": max(float(item["uncertainty"]) for item in vdatum_values if item.get("uncertainty") not in (None, "")),
            },
            "unavailable_samples": vdatum_unavailable,
            "qualification": "Spatially consistent modelled crosswalk evidence; it does not establish the Camp Ellis radar sensor zero tie or justify converting chart depths or USGS observations for production.",
        },
        "current_forcing": {
            "nws_gyx_rr9_retrieved": True,
            "issuance_time": rr9.get("issuanceTime"),
            "source": "NWS Gray/Portland RR9 total water level forecast product",
            "qualification": "Forcing source is available, but dynamic model execution remains gated by continuous local bathymetry, common vertical reference, and validation observations.",
        },
        "vertical_datum_gate_passed": False,
        "reason": "Authoritative metadata and modelled crosswalks were acquired, but no direct Camp Ellis sensor benchmark tie was found that supports an operational conversion or calibrated dynamic run.",
    }
    write_json(PROCESSED / "vertical-datum-audit.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
