#!/usr/bin/env python3
"""Capture a bounded, normalized LIVE-001 source qualification snapshot.

This is a read-only evidence tool.  It writes normalized summaries rather
than raw provider responses and never changes the production data path.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.error
from pathlib import Path
from urllib.parse import urlencode

from coastal_operational_adapters import (
    NOAA_DATA_URL,
    NDBC_URL,
    NERACOOS_ERDDAP_URL,
    USGS_URL,
    _json_fetch,
    _noaa_url,
    iso,
    parse_ndbc_text,
    parse_neracoos_erddap,
    parse_noaa_predictions,
    parse_noaa_water,
    parse_nws_grid,
    parse_nws_marine,
    parse_usgs_continuous,
    utc_now,
    _fetch,
)


def safe_json(url: str) -> tuple[dict | None, dict | None]:
    try:
        return _json_fetch(url), None
    except urllib.error.HTTPError as exc:
        return None, {"status": "unavailable", "detail": f"HTTP {exc.code}", "http_status": exc.code}
    except Exception as exc:
        return None, {"status": "unavailable", "detail": type(exc).__name__ + ": " + str(exc)[:180]}


def safe_text(url: str) -> tuple[str | None, dict | None]:
    try:
        return _fetch(url, "text/plain").decode("utf-8", errors="replace"), None
    except urllib.error.HTTPError as exc:
        return None, {"status": "unavailable", "detail": f"HTTP {exc.code}", "http_status": exc.code}
    except Exception as exc:
        return None, {"status": "unavailable", "detail": type(exc).__name__ + ": " + str(exc)[:180]}


def failed(adapter: str, url: str, error: dict, checked_at: dt.datetime) -> dict:
    return {"adapter": adapter, "requested_url": url, "source_status": error, "checked_at": iso(checked_at), "record_count": 0, "records": []}


def sample(record: dict) -> dict:
    keep = ("source_id", "station_id", "observation_time_utc", "valid_end_utc", "value", "unit", "vertical_reference", "quality_state", "variable", "prediction_type", "event", "severity", "zone_name")
    output = {key: record[key] for key in keep if key in record}
    if "variables" in record:
        output["variables"] = {key: record["variables"][key] for key in list(record["variables"])[:12]}
    return output


def summary(adapter: str, url: str, result: dict, checked_at: dt.datetime) -> dict:
    records = result.get("records") or []
    output = {
        "adapter": adapter,
        "requested_url": url,
        "checked_at": iso(checked_at),
        "source": result.get("source"),
        "geography": result.get("geography"),
        "source_status": result.get("source_status"),
        "freshness": result.get("freshness"),
        "quality": result.get("quality"),
        "record_count": len(records),
        "representative_records": [sample(records[0])] if records else [],
    }
    if len(records) > 1:
        output["representative_records"].append(sample(records[-1]))
    return output


def run() -> dict:
    checked_at = utc_now()
    day = checked_at.strftime("%Y%m%d")
    next_day = (checked_at + dt.timedelta(days=1)).strftime("%Y%m%d")
    result = {
        "schema_version": 1,
        "qualification_id": "LIVE-001",
        "checked_at": iso(checked_at),
        "read_only": True,
        "production_changed": False,
        "sources": [],
        "limitations": [
            "Normalized evidence is not a raw-response archive and is not a release claim.",
            "Portland 12/13/14 ft thresholds remain scoped to NOAA CO-OPS station 8418150 in MLLW.",
            "Offshore, river, zone, and modeled records are not substituted for local beach measurements.",
        ],
    }

    water_url = _noaa_url("water_level", "8418150", day, next_day)
    pred_url = _noaa_url("predictions", "8418150", day, next_day, interval="hilo")
    water_doc, water_error = safe_json(water_url)
    pred_doc, pred_error = safe_json(pred_url)
    result["sources"].append({"adapter": "noaa-coops-water-level", "requested_url": water_url, "result": summary("noaa-coops-water-level", water_url, parse_noaa_water(water_doc, retrieved_at=checked_at) if water_doc else {"source_status": water_error}, checked_at) if water_doc else failed("noaa-coops-water-level", water_url, water_error, checked_at)})
    result["sources"].append({"adapter": "noaa-coops-tide-predictions", "requested_url": pred_url, "result": summary("noaa-coops-tide-predictions", pred_url, parse_noaa_predictions(pred_doc, retrieved_at=checked_at) if pred_doc else {"source_status": pred_error}, checked_at) if pred_doc else failed("noaa-coops-tide-predictions", pred_url, pred_error, checked_at)})

    point_url = "https://api.weather.gov/points/43.472,-70.385"
    point_doc, point_error = safe_json(point_url)
    if point_doc:
        point_props = point_doc.get("properties") or {}
        grid_url = point_props.get("forecastGridData") or "https://api.weather.gov/gridpoints/GYX/70,49"
        grid_doc, grid_error = safe_json(grid_url)
        result["sources"].append({"adapter": "nws-gyx-coastal-grid", "requested_url": grid_url, "result": summary("nws-gyx-coastal-grid", grid_url, parse_nws_grid(grid_doc, retrieved_at=checked_at) if grid_doc else {"source_status": grid_error}, checked_at) if grid_doc else failed("nws-gyx-coastal-grid", grid_url, grid_error, checked_at)})
    else:
        result["sources"].append({"adapter": "nws-point-discovery", "requested_url": point_url, "result": failed("nws-point-discovery", point_url, point_error, checked_at)})

    zone_url = "https://api.weather.gov/zones/marine/ANZ154"
    alert_url = "https://api.weather.gov/alerts/active?zone=ANZ154"
    zone_doc, zone_error = safe_json(zone_url)
    alert_doc, alert_error = safe_json(alert_url)
    if zone_doc:
        marine = parse_nws_marine(zone_doc, alert_doc if alert_doc else {"features": []}, retrieved_at=checked_at)
        if alert_error:
            marine["source_status"]["detail"] = "Marine alerts unavailable: " + alert_error["detail"]
        result["sources"].append({"adapter": "nws-gyx-marine-zone", "requested_url": zone_url, "result": summary("nws-gyx-marine-zone", zone_url, marine, checked_at)})
    else:
        result["sources"].append({"adapter": "nws-gyx-marine-zone", "requested_url": zone_url, "result": failed("nws-gyx-marine-zone", zone_url, zone_error, checked_at)})

    ndbc_url = NDBC_URL.format(station="44007")
    ndbc_raw, ndbc_error = safe_text(ndbc_url)
    result["sources"].append({"adapter": "noaa-ndbc-realtime", "requested_url": ndbc_url, "result": summary("noaa-ndbc-realtime", ndbc_url, parse_ndbc_text(ndbc_raw, "44007", retrieved_at=checked_at) if ndbc_raw else {"source_status": ndbc_error}, checked_at) if ndbc_raw else failed("noaa-ndbc-realtime", ndbc_url, ndbc_error, checked_at)})

    usgs_query = {"f": "json", "limit": "10", "monitoring_location_id": "USGS-432742070225401", "parameter_code": "00065", "time": f"{(checked_at - dt.timedelta(hours=24)).isoformat().replace('+00:00', 'Z')}/{iso(checked_at)}"}
    usgs_url = USGS_URL + "?" + urlencode(usgs_query)
    usgs_doc, usgs_error = safe_json(usgs_url)
    result["sources"].append({"adapter": "usgs-continuous", "requested_url": usgs_url, "result": summary("usgs-continuous", usgs_url, parse_usgs_continuous(usgs_doc, "432742070225401", retrieved_at=checked_at) if usgs_doc else {"source_status": usgs_error}, checked_at) if usgs_doc else failed("usgs-continuous", usgs_url, usgs_error, checked_at)})

    neracoos_url = NERACOOS_ERDDAP_URL.format(dataset="M01_met")
    neracoos_doc, neracoos_error = safe_json(neracoos_url)
    variables = {"latitude": "degrees_north", "longitude": "degrees_east", "wind_speed": "m/s", "wind_direction": "degrees", "wind_gust": "m/s", "air_temperature": "degree_C"}
    result["sources"].append({"adapter": "neracoos-erddap", "requested_url": neracoos_url, "result": summary("neracoos-erddap", neracoos_url, parse_neracoos_erddap(neracoos_doc, "M01_met", variables, station="M01", retrieved_at=checked_at) if neracoos_doc else {"source_status": neracoos_error}, checked_at) if neracoos_doc else failed("neracoos-erddap", neracoos_url, neracoos_error, checked_at)})
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(run(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "status": "written"}, indent=2))


if __name__ == "__main__":
    main()
