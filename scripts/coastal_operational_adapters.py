"""Reusable, source-specific adapters for LIVE-001 coastal observations.

The adapters intentionally stop at a normalized, role-safe handoff.  They do
not publish data, infer local flood risk, or silently turn an unavailable
source into zero.  Network access is injected so deterministic tests can use
recorded representative responses without contacting a provider.
"""
from __future__ import annotations

import datetime as dt
import copy
import json
import math
import re
import urllib.error
import urllib.request
from typing import Any, Callable

DEFAULT_TIMEOUT = 20
USER_AGENT = "SacoCoastWatch-LIVE-001/1.0 (public coastal research adapter)"
NOAA_DATA_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
NDBC_URL = "https://www.ndbc.noaa.gov/data/realtime2/{station}.txt"
USGS_URL = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items"
NWS_POINT_URL = "https://api.weather.gov/points/{lat},{lon}"
# NERACOOS currently publishes the M01 dataset as ``M01_met``.  Keep the
# dataset configurable because ERDDAP names and deployment identifiers can
# change independently of the adapter contract.
NERACOOS_ERDDAP_URL = "https://data.neracoos.org/erddap/tabledap/{dataset}.json"


class AdapterError(ValueError):
    """A response cannot be safely normalized for its declared source."""


def parse_iso(value: Any) -> dt.datetime | None:
    if not value:
        return None
    try:
        parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return parsed.astimezone(dt.timezone.utc) if parsed.tzinfo else None


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(value: dt.datetime | None) -> str | None:
    return value.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z") if value else None


def number(value: Any, low: float | None = None, high: float | None = None) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(result):
        return None
    if low is not None and result < low:
        return None
    if high is not None and result > high:
        return None
    return result


def _fetch(url: str, accept: str = "application/json") -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urllib.request.urlopen(request, timeout=DEFAULT_TIMEOUT) as response:
        return response.read()


def _json_fetch(url: str) -> dict:
    return json.loads(_fetch(url).decode("utf-8"))


def _base(source_id: str, provider: str, product: str, url: str, geography: dict, retrieved_at: dt.datetime) -> dict:
    return {
        "schema_version": 1,
        "source": {"id": source_id, "provider": provider, "product": product, "url": url},
        "geography": geography,
        "retrieved_at": iso(retrieved_at),
        "source_status": {"status": "unavailable", "detail": None},
        "freshness": {"status": "unknown", "observed_at": None, "age_seconds": None, "max_age_seconds": None},
        "quality": {"status": "unassessed", "checks": []},
        "records": [],
        "limitations": [],
    }


def _check(name: str, status: str, detail: str | None = None) -> dict:
    item = {"name": name, "status": status}
    if detail:
        item["detail"] = detail
    return item


def _finish(result: dict, records: list[dict], checks: list[dict], retrieved_at: dt.datetime, max_age_seconds: int | None, observed_at: dt.datetime | None = None) -> dict:
    result["records"] = records
    result["quality"] = {"status": "qualified" if records and all(c["status"] == "pass" for c in checks) else ("degraded" if records else "unavailable"), "checks": checks}
    observed_at = observed_at or max((parse_iso(r.get("observation_time_utc")) for r in records), default=None)
    age = (retrieved_at - observed_at).total_seconds() if observed_at else None
    freshness_status = "unknown"
    if observed_at:
        if age is not None and age < -300:
            freshness_status = "future_dated"
        elif max_age_seconds is None:
            freshness_status = "observed"
        elif age <= max_age_seconds:
            freshness_status = "fresh"
        else:
            freshness_status = "stale"
    result["freshness"] = {"status": freshness_status, "observed_at": iso(observed_at), "age_seconds": round(age, 3) if age is not None else None, "max_age_seconds": max_age_seconds}
    if not records:
        result["source_status"] = {"status": "missing", "detail": result["source_status"].get("detail") or "No usable source records were returned."}
    elif freshness_status in {"stale", "future_dated"}:
        result["source_status"] = {"status": "stale", "detail": f"Latest source time is {freshness_status.replace('_', ' ')}."}
    elif result["quality"]["status"] == "degraded":
        result["source_status"] = {"status": "malformed", "detail": "Source records were returned but one or more contract checks failed."}
    else:
        result["source_status"] = {"status": "available", "detail": None}
    return result


def _failure(result: dict, status: str, detail: str) -> dict:
    result["source_status"] = {"status": status, "detail": detail[:300]}
    result["quality"] = {"status": "unavailable", "checks": []}
    return result


def recover_last_known_good(current: dict, previous: dict | None, now: dt.datetime | None = None, max_age_seconds: int = 6 * 3600) -> dict:
    """Use a bounded prior result only after the current attempt fails.

    The returned result is explicitly ``stale`` and records the recovery
    decision.  An expired or absent prior result is never promoted.
    """
    now = now or utc_now()
    current = current or {"schema_version": 1, "source_status": {"status": "unavailable", "detail": "No current result."}}
    current_status = (current.get("source_status") or {}).get("status")
    if current_status in {"available", "observed"}:
        current["recovery"] = {"status": "current", "used": False}
        return current
    previous_at = parse_iso((previous or {}).get("retrieved_at"))
    age = (now - previous_at).total_seconds() if previous_at else None
    if previous and previous_at and 0 <= age <= max_age_seconds:
        recovered = copy.deepcopy(previous)
        recovered["source_status"] = {"status": "stale", "detail": "Current source attempt failed; bounded last-known-good result retained."}
        freshness = recovered.setdefault("freshness", {})
        freshness.update({"status": "stale", "age_seconds": round(age, 3), "max_age_seconds": max_age_seconds})
        recovered["recovery"] = {"status": "last_known_good", "used": True, "origin_retrieved_at": iso(previous_at), "age_seconds": round(age, 3), "max_age_seconds": max_age_seconds}
        return recovered
    current["recovery"] = {"status": "expired_or_absent", "used": False, "age_seconds": round(age, 3) if age is not None else None, "max_age_seconds": max_age_seconds}
    return current


def _noaa_time(value: Any) -> dt.datetime | None:
    return parse_iso(str(value).replace(" ", "T") + "Z" if value and "T" not in str(value) else value)


def _source_time(value: Any) -> dt.datetime | None:
    """Parse ERDDAP ISO timestamps and CF epoch seconds."""
    if isinstance(value, (int, float)) and math.isfinite(float(value)):
        try:
            return dt.datetime.fromtimestamp(float(value), tz=dt.timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    return parse_iso(value)


def _noaa_url(product: str, station: str, start: str, end: str, datum: str = "MLLW", interval: str | None = None) -> str:
    params = {
        "product": product,
        "application": "sacocast-live-001",
        "begin_date": start,
        "end_date": end,
        "datum": datum,
        "station": station,
        "units": "english",
        "time_zone": "gmt",
        "format": "json",
    }
    if interval:
        params["interval"] = interval
    from urllib.parse import urlencode
    return NOAA_DATA_URL + "?" + urlencode(params)


def parse_noaa_water(doc: dict, station: str = "8418150", datum: str = "MLLW", retrieved_at: dt.datetime | None = None, max_age_seconds: int = 3600) -> dict:
    """Normalize NOAA CO-OPS six-minute observed water levels."""
    retrieved_at = retrieved_at or utc_now()
    metadata = doc.get("metadata") or {}
    url = NOAA_DATA_URL
    result = _base("noaa-coops-water-level", "NOAA CO-OPS", "water_level", url, {"station_id": station, "region_ids": ["saco-bay"], "applicability": "Portland reference gauge; thresholds are scoped to this station only."}, retrieved_at)
    result["source"].update({"station_id": station, "datum": datum, "role": "measured"})
    rows = doc.get("data")
    if not isinstance(rows, list):
        return _failure(result, "malformed", "NOAA water-level response did not contain a data array.")
    checks = [
        _check("station", "pass" if str(metadata.get("id") or station) == station else "fail", "station metadata must match the requested gauge"),
        _check("vertical_datum", "pass" if datum == "MLLW" else "fail", "Portland thresholds are only valid in MLLW"),
        _check("unit", "pass"),
    ]
    records = []
    for row in rows:
        observed = _noaa_time(row.get("t"))
        value = number(row.get("v"))
        if not observed or value is None:
            continue
        records.append({
            "source_id": "noaa-coops-water-level",
            "station_id": station,
            "observation_time_utc": iso(observed),
            "retrieved_at_utc": iso(retrieved_at),
            "value": value,
            "unit": "ft",
            "vertical_reference": datum,
            "quality_state": "provisional" if str(row.get("q") or "").lower() == "p" else "unclassified",
            "quality_flag": row.get("f"),
            "provenance_ref": NOAA_DATA_URL,
            "data_role": "measured",
            "version": 1,
        })
    return _finish(result, records, checks, retrieved_at, max_age_seconds)


def parse_noaa_predictions(doc: dict, station: str = "8418150", datum: str = "MLLW", retrieved_at: dt.datetime | None = None) -> dict:
    """Normalize NOAA CO-OPS high/low astronomical tide predictions."""
    retrieved_at = retrieved_at or utc_now()
    result = _base("noaa-coops-tide-predictions", "NOAA CO-OPS", "predictions", NOAA_DATA_URL, {"station_id": station, "region_ids": ["saco-bay"], "applicability": "Portland astronomical tide reference; not a beach observation."}, retrieved_at)
    result["source"].update({"station_id": station, "datum": datum, "role": "predicted"})
    rows = doc.get("predictions")
    if not isinstance(rows, list):
        return _failure(result, "malformed", "NOAA prediction response did not contain a predictions array.")
    checks = [_check("vertical_datum", "pass" if datum == "MLLW" else "fail", "Portland thresholds are only valid in MLLW"), _check("prediction_type", "pass")]
    records = []
    for row in rows:
        predicted = _noaa_time(row.get("t")); value = number(row.get("v"))
        if not predicted or value is None or row.get("type") not in {"H", "L"}:
            continue
        records.append({
            "source_id": "noaa-coops-tide-predictions", "station_id": station,
            "observation_time_utc": iso(predicted), "retrieved_at_utc": iso(retrieved_at),
            "value": value, "unit": "ft", "vertical_reference": datum,
            "quality_state": "official_prediction", "prediction_type": row.get("type"),
            "provenance_ref": NOAA_DATA_URL, "data_role": "predicted", "version": 1,
        })
    return _finish(result, records, checks, retrieved_at, None, retrieved_at)


def fetch_noaa_portland(start: str, end: str, retrieved_at: dt.datetime | None = None, fetcher: Callable[[str], dict] | None = None) -> dict:
    """Fetch both current Portland observations and upcoming tide highs/lows."""
    retrieved_at = retrieved_at or utc_now(); fetcher = fetcher or _json_fetch
    obs_url = _noaa_url("water_level", "8418150", start, end)
    pred_url = _noaa_url("predictions", "8418150", start, end, interval="hilo")
    try:
        observed = parse_noaa_water(fetcher(obs_url), retrieved_at=retrieved_at)
        predictions = parse_noaa_predictions(fetcher(pred_url), retrieved_at=retrieved_at)
    except urllib.error.HTTPError as exc:
        return {"schema_version": 1, "source_status": {"status": "unavailable", "detail": f"NOAA CO-OPS returned HTTP {exc.code}."}, "observations": {}, "retrieved_at": iso(retrieved_at)}
    except Exception as exc:
        return {"schema_version": 1, "source_status": {"status": "unavailable", "detail": "NOAA CO-OPS request failed: " + type(exc).__name__}, "observations": {}, "retrieved_at": iso(retrieved_at)}
    return {"schema_version": 1, "source_status": {"status": "available" if observed["source_status"]["status"] == "available" and predictions["source_status"]["status"] == "available" else "degraded", "detail": None}, "retrieved_at": iso(retrieved_at), "observations": observed, "predictions": predictions}


def _interval(value: Any) -> tuple[dt.datetime | None, dt.datetime | None]:
    try:
        start, duration = str(value).split("/", 1)
        begin = parse_iso(start)
        match = re.fullmatch(r"P(?:(\d+(?:\.\d+)?)D)?(?:T(?:(\d+(?:\.\d+)?)H)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?)?", duration)
        if not begin or not match:
            return None, None
        days, hours, minutes, seconds = (float(item or 0) for item in match.groups())
        return begin, begin + dt.timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
    except (TypeError, ValueError):
        return None, None


def parse_nws_grid(doc: dict, retrieved_at: dt.datetime | None = None, region_id: str = "saco-bay", horizon_hours: int = 72) -> dict:
    """Normalize native NWS coastal-grid intervals without beach transformation."""
    retrieved_at = retrieved_at or utc_now(); props = doc.get("properties") or {}
    url = doc.get("id") or "https://api.weather.gov/gridpoints/GYX/70,49"
    result = _base("nws-gyx-coastal-grid", "National Weather Service", "native forecast grid", url, {"region_ids": [region_id], "applicability": "NWS GYX coastal grid cell; not a beach footprint."}, retrieved_at)
    result["source"].update({"grid_id": "GYX/70,49", "role": "modeled"})
    updated = parse_iso(props.get("updateTime"))
    variables = {"waveHeight": ("m", "wave_height"), "wavePeriod": ("s", "wave_period"), "windSpeed": ("km_h-1", "wind_speed"), "quantitativePrecipitation": ("mm", "precipitation")}
    records = []
    for name, (fallback_unit, role_name) in variables.items():
        item = props.get(name) or {}; unit = item.get("uom") or fallback_unit
        for point in item.get("values") or []:
            begin, end = _interval(point.get("validTime")); value = number(point.get("value"))
            if not begin or not end or value is None:
                continue
            if begin > retrieved_at + dt.timedelta(hours=horizon_hours):
                continue
            records.append({"source_id": "nws-gyx-coastal-grid", "station_id": "GYX/70,49", "observation_time_utc": iso(begin), "valid_end_utc": iso(end), "retrieved_at_utc": iso(retrieved_at), "value": value, "unit": unit, "vertical_reference": "not_applicable", "quality_state": "official_guidance", "variable": role_name, "provenance_ref": url, "data_role": "modeled", "version": 1})
    checks = [_check("grid_identity", "pass" if "GYX" in url else "fail"), _check("native_intervals", "pass" if records else "fail", "validTime intervals must parse without interpolation")]
    return _finish(result, records, checks, retrieved_at, 12 * 3600, updated or retrieved_at)


def parse_nws_marine(zone_doc: dict, alerts_doc: dict | None = None, retrieved_at: dt.datetime | None = None, zone_id: str = "ANZ154") -> dict:
    """Normalize official marine-zone identity and active NWS marine alerts."""
    retrieved_at = retrieved_at or utc_now(); props = zone_doc.get("properties") or {}
    url = zone_doc.get("id") or f"https://api.weather.gov/zones/marine/{zone_id}"
    result = _base("nws-gyx-marine-zone", "National Weather Service", "marine zone and active alerts", url, {"zone_id": zone_id, "region_ids": ["saco-bay"], "applicability": props.get("name") or "Official marine zone; not a beach forecast."}, retrieved_at)
    result["source"].update({"zone_id": zone_id, "role": "reported"})
    records = []
    if props.get("id") == zone_id or zone_id in str(props.get("name") or ""):
        records.append({"source_id": "nws-gyx-marine-zone", "station_id": zone_id, "observation_time_utc": iso(retrieved_at), "retrieved_at_utc": iso(retrieved_at), "value": 1, "unit": "zone", "vertical_reference": "not_applicable", "quality_state": "official_zone", "zone_name": props.get("name"), "provenance_ref": url, "data_role": "reported", "version": 1})
    for feature in (alerts_doc or {}).get("features") or []:
        alert = feature.get("properties") or {}; effective = parse_iso(alert.get("effective")) or retrieved_at
        records.append({"source_id": "nws-gyx-marine-alerts", "station_id": zone_id, "observation_time_utc": iso(effective), "retrieved_at_utc": iso(retrieved_at), "value": 1, "unit": "alert", "vertical_reference": "not_applicable", "quality_state": "official_alert", "event": alert.get("event"), "severity": alert.get("severity"), "headline": alert.get("headline"), "expires": alert.get("expires"), "area": alert.get("areaDesc"), "provenance_ref": feature.get("id") or url, "data_role": "reported", "version": 1})
    checks = [_check("zone_identity", "pass" if props.get("id") == zone_id else "fail"), _check("alert_shape", "pass" if isinstance((alerts_doc or {}).get("features", []), list) else "fail")]
    return _finish(result, records, checks, retrieved_at, 6 * 3600, retrieved_at)


def parse_ndbc_text(raw: str, station: str, retrieved_at: dt.datetime | None = None, max_age_seconds: int = 7200) -> dict:
    """Parse NDBC standard meteorological text, retaining native variables."""
    retrieved_at = retrieved_at or utc_now(); url = NDBC_URL.format(station=station)
    result = _base("noaa-ndbc-realtime", "NOAA NDBC", "standard meteorological observations", url, {"station_id": station, "region_ids": ["gulf-of-maine", "saco-bay"], "applicability": "Offshore station context; not a local breaking-wave measurement."}, retrieved_at)
    result["source"].update({"station_id": station, "role": "measured"})
    header = None; records = []
    for line in str(raw or "").splitlines():
        fields = line.split()
        if line.startswith("#") and "WSPD" in fields and "WVHT" in fields:
            header = [field.lstrip("#") for field in fields]; continue
        if not header or not fields or len(fields) < len(header) or fields[0].startswith("#"):
            continue
        row = dict(zip(header, fields))
        try:
            year = int(row.get("YY", row.get("YYYY"))); year += 2000 if year < 100 else 0
            observed = dt.datetime(year, int(row["MM"]), int(row["DD"]), int(row["hh"]), int(row["mm"]), tzinfo=dt.timezone.utc)
        except (KeyError, TypeError, ValueError):
            continue
        variables = {name: number(row.get(name), -999, 999) for name in ("WSPD", "WDIR", "GST", "WVHT", "DPD", "APD", "MWD", "PRES", "ATMP", "WTMP") if number(row.get(name), -999, 999) is not None}
        if not variables:
            continue
        primary = variables.get("WVHT") if variables.get("WVHT") is not None else variables.get("WSPD")
        primary_unit = "m" if variables.get("WVHT") is not None else "m/s"
        records.append({"source_id": "noaa-ndbc-realtime", "station_id": station, "observation_time_utc": iso(observed), "retrieved_at_utc": iso(retrieved_at), "value": primary, "unit": primary_unit, "vertical_reference": "not_applicable", "quality_state": "native_standard_report", "variables": variables, "provenance_ref": url, "data_role": "measured", "version": 1})
    checks = [_check("header", "pass" if header else "fail", "NDBC standard report header is required"), _check("station", "pass" if station else "fail")]
    if not header:
        return _failure(result, "malformed", "NDBC standard report header is required.")
    return _finish(result, records, checks, retrieved_at, max_age_seconds)


def parse_usgs_continuous(doc: dict, site_id: str, parameter_code: str = "00065", retrieved_at: dt.datetime | None = None, max_age_seconds: int = 7200) -> dict:
    """Normalize USGS OGC continuous observations without datum conversion."""
    retrieved_at = retrieved_at or utc_now(); url = USGS_URL
    result = _base("usgs-continuous", "USGS", "continuous observation", url, {"station_id": site_id, "region_ids": ["saco-bay"], "applicability": "Source-native gauge or river context; not MLLW unless explicitly supplied by USGS."}, retrieved_at)
    result["source"].update({"station_id": site_id, "parameter_code": parameter_code, "role": "measured"})
    features = doc.get("features")
    if not isinstance(features, list):
        return _failure(result, "malformed", "USGS response did not contain a features array.")
    records = []
    for feature in features:
        props = feature.get("properties") or feature
        feature_site = str(props.get("monitoring_location_id") or props.get("site_no") or "").replace("USGS-", "")
        parameter = str(props.get("parameter_code") or "")
        observed = parse_iso(props.get("time")); value = number(props.get("value"))
        if feature_site != site_id or parameter != parameter_code or not observed or value is None:
            continue
        records.append({"source_id": "usgs-continuous", "station_id": site_id, "observation_time_utc": iso(observed), "retrieved_at_utc": iso(retrieved_at), "value": value, "unit": props.get("unit_of_measure") or "ft", "vertical_reference": props.get("measurement_datum") or "native_gage_reference", "quality_state": props.get("approval_status") or "unclassified", "qualifier": props.get("qualifier"), "provenance_ref": url, "data_role": "measured", "version": 1})
    checks = [_check("station", "pass" if records or not features else "fail", "site and parameter must match the request"), _check("native_datum", "pass", "no conversion to MLLW is performed")]
    return _finish(result, records, checks, retrieved_at, max_age_seconds)


def parse_neracoos_erddap(doc: dict, dataset: str, variables: dict[str, str], station: str | None = None, retrieved_at: dt.datetime | None = None, max_age_seconds: int = 7200) -> dict:
    """Parse an IOOS/NERACOOS ERDDAP table response with configured units.

    ``variables`` maps ERDDAP column names to role-safe units, for example
    ``{"time": "datetime", "latitude": "degrees_north", "PRES": "dbar"}``.
    """
    retrieved_at = retrieved_at or utc_now(); url = NERACOOS_ERDDAP_URL.format(dataset=dataset)
    result = _base("neracoos-erddap", "NERACOOS", "ERDDAP time series", url, {"station_id": station, "region_ids": ["gulf-of-maine", "saco-bay"], "applicability": "Configured NERACOOS station only; station geography must be supplied by the dataset metadata."}, retrieved_at)
    result["source"].update({"dataset": dataset, "station_id": station, "role": "measured"})
    table = doc.get("table") or {}; columns = table.get("columnNames"); rows = table.get("rows")
    if not isinstance(columns, list) or not isinstance(rows, list):
        return _failure(result, "malformed", "NERACOOS ERDDAP response did not contain table columnNames and rows.")
    index = {name: position for position, name in enumerate(columns)}; time_name = next((name for name in ("time", "datetime", "time_utc") if name in index), None)
    if not time_name:
        return _failure(result, "malformed", "NERACOOS ERDDAP response has no recognized time column.")
    records = []
    for row in rows:
        if not isinstance(row, list) or len(row) < len(columns):
            continue
        observed = _source_time(row[index[time_name]])
        values = {name: row[pos] for name, pos in index.items() if name in variables and name != time_name and number(row[pos]) is not None}
        if not observed or not values:
            continue
        primary = next(iter(values)); records.append({"source_id": "neracoos-erddap", "station_id": station or str(values.get("station") or dataset), "observation_time_utc": iso(observed), "retrieved_at_utc": iso(retrieved_at), "value": number(values[primary]), "unit": variables.get(primary, "native"), "vertical_reference": "not_applicable", "quality_state": "native_erddap", "variables": values, "provenance_ref": url, "data_role": "measured", "version": 1})
    checks = [_check("table_shape", "pass"), _check("time_column", "pass"), _check("configured_units", "pass" if variables else "fail")]
    return _finish(result, records, checks, retrieved_at, max_age_seconds)


def fetch_text_adapter(url: str, parser: Callable[[str], dict]) -> dict:
    """Fetch a text source and let its parser preserve source-specific state."""
    try:
        return parser(_fetch(url, "text/plain, application/json").decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        return {"schema_version": 1, "source_status": {"status": "unavailable", "detail": f"upstream returned HTTP {exc.code}"}}
    except Exception as exc:
        return {"schema_version": 1, "source_status": {"status": "unavailable", "detail": "upstream request failed: " + type(exc).__name__}}
