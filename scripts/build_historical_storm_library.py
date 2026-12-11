#!/usr/bin/env python3
"""Acquire bounded, provenance-first historical coastal storm observations.

The NOAA CO-OPS station is the Portland gauge only.  This library never turns
that gauge into a beach measurement, and it keeps NDBC/USGS gaps explicit.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
UA = "SacoCast-Campaign-III/1.0 (historical coastal research; github.com/nycguy/saco-coast-watch)"
COOPS = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
MAX_BYTES = 2 * 1024 * 1024

EVENTS = [
    {"id": "portland-2018-01-coastal-flood", "name": "January 2018 Coastal Flood", "begin": "20180103", "end": "20180106", "impact_key": "coastal-2018-jan"},
    {"id": "portland-2022-12-coastal-storm", "name": "December 2022 Coastal Storm", "begin": "20221222", "end": "20221225", "impact_key": "coastal-2022-dec"},
    {"id": "portland-2024-01-10-coastal-storm", "name": "January 10, 2024 Coastal Storm", "begin": "20240109", "end": "20240112", "impact_key": "coastal-2024-jan-10"},
    {"id": "portland-2024-01-13-coastal-storm", "name": "January 13, 2024 Coastal Storm", "begin": "20240112", "end": "20240115", "impact_key": "coastal-2024-jan-13"},
]


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_stamp(value: str) -> dt.datetime:
    return dt.datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


def get_json(params: dict[str, str]) -> tuple[dict, str, str]:
    query = dict(params, application="sacocast-campaign-3")
    url = COOPS + "?" + urlencode(query)
    request = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urlopen(request, timeout=24) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("CO-OPS response exceeded bounded byte cap")
    return json.loads(raw.decode("utf-8")), url, hashlib.sha256(raw).hexdigest()


def finite(value: object) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def rows(document: dict, key: str, transform) -> list[dict]:
    result = []
    for item in document.get("data", document.get("predictions", [])):
        stamp = item.get("t")
        value = finite(item.get(key))
        if not isinstance(stamp, str) or value is None:
            continue
        try:
            parsed = parse_stamp(stamp)
        except ValueError:
            continue
        result.append(transform(parsed, value, item))
    return result


def downsample(records: list[dict], step_minutes: int = 30) -> list[dict]:
    return [row for row in records if dt.datetime.fromisoformat(row["observed_at"].replace("Z", "+00:00")).minute % step_minutes == 0]


def nearest_prediction(observed: list[dict], predictions: list[dict]) -> list[dict]:
    pred_times = [(dt.datetime.fromisoformat(item["valid_at"].replace("Z", "+00:00")), item) for item in predictions]
    result = []
    for item in observed:
        stamp = dt.datetime.fromisoformat(item["observed_at"].replace("Z", "+00:00"))
        if not pred_times:
            continue
        match_time, match = min(pred_times, key=lambda pair: abs((pair[0] - stamp).total_seconds()))
        if abs((match_time - stamp).total_seconds()) <= 31 * 60:
            result.append({"observed_at": item["observed_at"], "observed_ft_mllw": item["value_ft_mllw"], "prediction_at": match["valid_at"], "astronomical_prediction_ft_mllw": match["value_ft_mllw"], "departure_ft": round(item["value_ft_mllw"] - match["value_ft_mllw"], 3), "method": "nearest hourly astronomical prediction within 31 minutes"})
    return result


def inherited_impacts() -> dict[str, list[dict]]:
    path = ROOT / "docs/campaign-12h/historical-library-seed.json"
    try:
        seed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {event.get("id"): event.get("evidence", []) for event in seed.get("events", []) if isinstance(event, dict)}


def unavailable_source(provider: str, reason: str, url: str) -> dict:
    return {"provider": provider, "status": "unavailable", "url": url, "reason": reason, "records": [], "limitation": "No substitute station or fabricated historical values are used."}


def acquire_event(event: dict, *, offline: bool = False) -> dict:
    source_records = []
    base = {"station": "8418150", "station_name": "Portland", "datum": "MLLW", "geography": "NOAA CO-OPS Portland gauge", "begin": event["begin"], "end": event["end"]}
    if offline:
        return {**base, "status": "unavailable", "sources": [unavailable_source("NOAA CO-OPS", "offline deterministic build", COOPS)], "water_level": [], "astronomical_tide": [], "departure": [], "wind": [], "air_pressure": [], "wave": unavailable_source("NOAA NDBC", "offline deterministic build", "https://www.ndbc.noaa.gov/data/historical/stdmet/44007h2024.txt.gz"), "river": unavailable_source("USGS", "offline deterministic build", "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items")}
    common = {"station": "8418150", "begin_date": event["begin"], "end_date": event["end"], "time_zone": "gmt", "units": "english", "format": "json"}
    def fetch(product: str, key: str, transform, extra: dict | None = None):
        params = {**common, "product": product, **(extra or {})}
        try:
            document, url, digest = get_json(params)
            metadata = document.get("metadata") or {}
            if product != "predictions" and (str(metadata.get("id")) != "8418150" or metadata.get("name") != "Portland"):
                raise ValueError("station identity mismatch")
            parsed = rows(document, key, transform)
            source_records.append({"provider": "NOAA CO-OPS", "product": product, "status": "available" if parsed else "missing", "url": url, "raw_sha256": digest, "record_count": len(parsed), "role": {"water_level": "observed water level", "predictions": "astronomical tide prediction", "wind": "observed wind speed and gust", "air_pressure": "observed atmospheric pressure"}.get(product, product), "station": "8418150", "datum": "MLLW" if product in {"water_level", "predictions"} else "not_applicable"})
            return parsed
        except Exception as exc:
            source_records.append({"provider": "NOAA CO-OPS", "product": product, "status": "unavailable", "url": COOPS, "raw_sha256": None, "record_count": 0, "reason": type(exc).__name__ + ": " + str(exc)[:160]})
            return []
    water = fetch("water_level", "v", lambda stamp, value, item: {"observed_at": iso(stamp), "value_ft_mllw": round(value, 3), "quality": item.get("q"), "sigma_ft": finite(item.get("s"))}, {"datum": "MLLW"})
    predictions = fetch("predictions", "v", lambda stamp, value, item: {"valid_at": iso(stamp), "value_ft_mllw": round(value, 3)}, {"interval": "h", "datum": "MLLW"})
    wind = fetch("wind", "s", lambda stamp, value, item: {"observed_at": iso(stamp), "speed_knots": round(value, 3), "gust_knots": finite(item.get("g")), "direction_deg": finite(item.get("d")), "direction_cardinal": item.get("dr")})
    pressure = fetch("air_pressure", "v", lambda stamp, value, item: {"observed_at": iso(stamp), "pressure_mb": round(value, 2)})
    water = downsample(water)
    wind = downsample(wind)
    pressure = downsample(pressure)
    impacts = inherited_impacts().get(event["impact_key"], [])
    return {**base, "status": "available" if water and predictions else "partial", "sources": source_records, "water_level": water, "astronomical_tide": predictions, "departure": nearest_prediction(water, predictions), "wind": wind, "air_pressure": pressure, "wave": unavailable_source("NOAA NDBC", "historical NDBC/alternative endpoints returned HTTP 403 in this environment", "https://www.ndbc.noaa.gov/data/historical/stdmet/44007h2024.txt.gz"), "river": unavailable_source("USGS", "USGS historical request returned HTTP 403 in this environment", "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items"), "documented_impacts": impacts, "limitations": ["Portland observations and predictions are station-specific and remain in ft MLLW.", "Departure is observed water level minus nearest hourly astronomical prediction; it is not a surge decomposition.", "Wave and river records are unavailable for this capture and are not inferred."]}


def build(output: Path, *, offline: bool = False, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(UTC).replace(microsecond=0)
    events = [acquire_event(event, offline=offline) | {"id": event["id"], "name": event["name"], "window": {"begin": event["begin"], "end": event["end"]}} for event in EVENTS]
    document = {"schema_version": 1, "library_id": "coastal-storm-observations-v1", "generated_at": iso(now), "station": {"id": "8418150", "name": "Portland", "datum": "MLLW", "latitude": 43.6581, "longitude": -70.2442}, "events": events, "methodology": {"sampling": "CO-OPS 6-minute records retained at 30-minute cadence for bounded artifact size; raw response SHA-256 retained per product.", "departure": "Observed water level minus nearest hourly NOAA astronomical prediction within 31 minutes.", "wave_role": "NDBC/NERACOOS historical wave observations are not substituted when unavailable.", "river_role": "USGS Cornish river records are not substituted when unavailable."}, "limitations": ["This is a bounded event library, not a continuous archive.", "Documented impacts are source-linked narratives and are not local measurements.", "No forecast accuracy or beach exposure claim is made."]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return document


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "data/historical-storms.json")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    document = build(args.output, offline=args.offline)
    print(json.dumps({"events": len(document["events"]), "output": str(args.output), "statuses": [event["status"] for event in document["events"]]}, sort_keys=True))
