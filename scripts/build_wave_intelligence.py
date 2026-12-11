#!/usr/bin/env python3
"""Normalize bounded NWS coastal-grid wave guidance.

The NWS GYX/70,49 grid is a coastal-grid guidance source, not an observed
breaking-wave measurement at a beach.  This reader keeps each native field in
its own lane, preserves valid intervals and reports missing directional or
partition fields explicitly.  It never derives beach wave height, runup,
energy flux or an impact score.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
URL = "https://api.weather.gov/gridpoints/GYX/70,49"
WATER_DENSITY_KG_M3 = 1025.0
GRAVITY_M_S2 = 9.80665
FIELD_SPECS = {
    "waveHeight": ("wave_height", "NWS wave height", "m"),
    "wavePeriod": ("wave_period", "NWS wave period", "s"),
    "wavePeriod2": ("wave_period_2", "NWS secondary wave period", "s"),
    "waveDirection": ("wave_direction", "NWS wave direction", "deg"),
    "primarySwellHeight": ("primary_swell_height", "NWS primary swell height", "m"),
    "primarySwellDirection": ("primary_swell_direction", "NWS primary swell direction", "deg"),
    "windWaveHeight": ("wind_wave_height", "NWS wind-wave height", "m"),
    "windWavePeriod": ("wind_wave_period", "NWS wind-wave period", "s"),
    "windWaveDirection": ("wind_wave_direction", "NWS wind-wave direction", "deg"),
}
ISO_DURATION = re.compile(
    r"^P(?:(?P<days>\d+(?:\.\d+)?)D)?"
    r"(?:T(?:(?P<hours>\d+(?:\.\d+)?)H)?"
    r"(?:(?P<minutes>\d+(?:\.\d+)?)M)?"
    r"(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?$"
)


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def number(value: object) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def duration(value: object) -> dt.timedelta | None:
    if not isinstance(value, str):
        return None
    match = ISO_DURATION.fullmatch(value)
    if not match:
        return None
    seconds = sum(
        float(match.group(name) or 0) * multiplier
        for name, multiplier in (("days", 86400), ("hours", 3600), ("minutes", 60), ("seconds", 1))
    )
    return dt.timedelta(seconds=seconds) if seconds > 0 else None


def interval(value: object) -> tuple[dt.datetime, dt.datetime] | None:
    if not isinstance(value, str) or "/" not in value:
        return None
    start_text, duration_text = value.split("/", 1)
    start = parse_time(start_text)
    span = duration(duration_text)
    return (start, start + span) if start and span else None


def valid_polygon(geometry: object) -> bool:
    if not isinstance(geometry, dict) or geometry.get("type") != "Polygon":
        return False
    rings = geometry.get("coordinates")
    if not isinstance(rings, list) or not rings or not isinstance(rings[0], list) or len(rings[0]) < 4:
        return False
    return all(isinstance(point, list) and len(point) == 2 and number(point[0]) is not None and number(point[1]) is not None for point in rings[0])


def endpoint_change(points: list[dict], unit: str) -> dict:
    """Describe only the first-to-last native guidance change.

    This is a display aid, not a fitted trend or a prediction.  The tolerances
    keep tiny representation changes from being presented as meaningful.
    """
    if unit == "deg":
        return {
            "status": "not_applicable",
            "direction": "unavailable",
            "sample_count": len(points),
            "method": "Direction is circular; no linear endpoint change is inferred from degrees.",
        }
    if len(points) < 2:
        return {
            "status": "insufficient_sample",
            "direction": "unavailable",
            "sample_count": len(points),
            "method": "Requires at least two native intervals; no interpolation or extrapolation.",
        }
    first = number(points[0].get("value"))
    last = number(points[-1].get("value"))
    if first is None or last is None:
        return {
            "status": "unavailable",
            "direction": "unavailable",
            "sample_count": len(points),
            "method": "Native values are incomplete; no trend is inferred.",
        }
    epsilon = {"m": 0.05, "s": 0.5}.get(unit, 0.01)
    delta = round(last - first, 4)
    direction = "rising" if delta > epsilon else "falling" if delta < -epsilon else "steady"
    return {
        "status": "available",
        "direction": direction,
        "sample_count": len(points),
        "first_value": round(first, 4),
        "last_value": round(last, 4),
        "change": delta,
        "tolerance": epsilon,
        "method": "First-to-last native guidance interval only; no smoothing, interpolation, or beach transformation.",
    }


def linear_wave_energy_density(points: list[dict]) -> dict:
    """Calculate E = rho*g*Hs^2/16 for source-native significant wave height.

    This is a bulk linear-wave energy density estimate in J/m². It is not
    energy flux, nearshore transformation, breaking-wave energy, runup, or an
    impact score; those require additional source and bathymetric evidence.
    """
    indicators = []
    for point in points:
        height = number(point.get("value"))
        if height is None or height < 0:
            continue
        indicators.append({"valid_at": point["valid_at"], "valid_end": point["valid_end"], "value_j_m2": round(WATER_DENSITY_KG_M3 * GRAVITY_M_S2 * height * height / 16.0, 2), "source_height_m": point["value"]})
    return {
        "status": "available" if indicators else "unavailable",
        "unit": "J/m²",
        "points": indicators,
        "method": "Linear bulk wave energy density E = rho*g*Hs²/16 using rho=1025 kg/m³ and source-native wave height Hs; no energy flux or nearshore transformation.",
        "limitations": "Only a source-native significant-wave-height energy-density estimate; not beach wave energy, runup, setup, inundation, or impact severity.",
    }


def unavailable(reason: str, at: dt.datetime, *, source_url: str = URL, grid_id: str = "GYX/70,49", applicable_region_ids: list[str] | None = None) -> dict:
    return {
        "schema_version": 1,
        "status": "unavailable",
        "generated_at": iso(at),
        "source": {"provider": "National Weather Service", "url": source_url, "grid_id": grid_id},
        "applicable_region_ids": applicable_region_ids or [],
        "lanes": [],
        "unsupported_fields": [spec[0] for spec in FIELD_SPECS.values()],
        "derived_indicators": {"linear_wave_energy_density": {"status": "unavailable", "unit": "J/m²", "points": [], "method": "Requires source-native wave height.", "limitations": "No source-native wave height was published; no energy indicator is inferred."}},
        "reason": reason,
        "limitations": "NWS coastal-grid guidance is not a beach breaking-wave forecast; missing data is unavailable, not zero risk.",
    }


def parse_series(field: object, key: str, at: dt.datetime, horizon_hours: int) -> tuple[dict | None, str | None]:
    if not isinstance(field, dict) or not isinstance(field.get("values"), list):
        return None, "field is missing or malformed"
    expected_unit = "wmoUnit:m" if key in {"waveHeight", "primarySwellHeight", "windWaveHeight"} else "nwsUnit:s" if "Period" in key else None
    direction_field = key in {"waveDirection", "primarySwellDirection", "windWaveDirection"}
    if direction_field and field.get("uom") not in {"wmoUnit:degree_(angle)", "wmoUnit:deg", "deg"}:
        return None, "unexpected native direction unit"
    if expected_unit and field.get("uom") != expected_unit:
        return None, "unexpected native unit"
    points = []
    seen = set()
    end_limit = at + dt.timedelta(hours=horizon_hours)
    for row in field["values"]:
        if not isinstance(row, dict):
            return None, "interval row is malformed"
        parsed = interval(row.get("validTime"))
        value = number(row.get("value"))
        if not parsed or value is None or value < 0 or (direction_field and value > 360):
            return None, "interval or value is malformed"
        start, end = parsed
        if end <= start or start in seen:
            return None, "duplicate or non-positive interval"
        seen.add(start)
        if end <= at - dt.timedelta(minutes=10) or start > end_limit:
            continue
        point = {"valid_at": iso(start), "valid_end": iso(end), "value": round(value, 4), "unit": "m" if expected_unit == "wmoUnit:m" else "s" if expected_unit == "nwsUnit:s" else "deg"}
        if expected_unit == "wmoUnit:m":
            point["value_ft"] = round(value * 3.280839895, 3)
        points.append(point)
    points.sort(key=lambda item: item["valid_at"])
    result = {"status": "available" if points else "missing", "points": points}
    if points:
        result["endpoint_change"] = endpoint_change(points, result["points"][0]["unit"])
    return result, None


def parse(document: object, at: dt.datetime | None = None, horizon_hours: int = 72, max_age_hours: int = 12, *, source_url: str = URL, grid_id: str = "GYX/70,49", applicable_region_ids: list[str] | None = None) -> dict:
    at = at or dt.datetime.now(UTC).replace(microsecond=0)
    if not isinstance(document, dict) or not isinstance(document.get("properties"), dict):
        return unavailable("NWS grid response is missing properties", at, source_url=source_url, grid_id=grid_id, applicable_region_ids=applicable_region_ids)
    properties = document["properties"]
    update_time = parse_time(properties.get("updateTime"))
    if not update_time:
        return unavailable("NWS grid update time is missing or malformed", at, source_url=source_url, grid_id=grid_id, applicable_region_ids=applicable_region_ids)
    if update_time > at + dt.timedelta(minutes=10):
        return unavailable("NWS grid update time is future-dated", at, source_url=source_url, grid_id=grid_id, applicable_region_ids=applicable_region_ids)
    age = at - update_time
    status = "stale" if age > dt.timedelta(hours=max_age_hours) else "available"
    geometry = document.get("geometry")
    if not valid_polygon(geometry):
        return unavailable("NWS grid coverage polygon is missing or malformed", at, source_url=source_url, grid_id=grid_id, applicable_region_ids=applicable_region_ids)
    lanes = []
    unsupported = []
    for field_name, (lane_id, label, _) in FIELD_SPECS.items():
        field = properties.get(field_name)
        if field is None or not isinstance(field, dict) or not field.get("values"):
            unsupported.append(lane_id)
            continue
        parsed, error = parse_series(field, field_name, at, horizon_hours)
        if error:
            return unavailable(f"{field_name}: {error}", at, source_url=source_url, grid_id=grid_id, applicable_region_ids=applicable_region_ids)
        if parsed and parsed["status"] == "available":
            lanes.append({"id": lane_id, "label": label, "source_type": "nws_coastal_grid_guidance", "unit": parsed["points"][0]["unit"], "status": parsed["status"], "points": parsed["points"], "endpoint_change": parsed.get("endpoint_change"), "limitation": "Native NWS grid guidance; not a beach breaking-wave measurement."})
        else:
            unsupported.append(lane_id)
    height_lane = next((lane for lane in lanes if lane["id"] == "wave_height"), None)
    derived = {"linear_wave_energy_density": linear_wave_energy_density(height_lane["points"])} if height_lane else {"linear_wave_energy_density": {"status": "unavailable", "unit": "J/m²", "points": [], "method": "Requires source-native wave height.", "limitations": "No source-native wave height was published; no energy indicator is inferred."}}
    return {
        "schema_version": 1,
        "status": status if lanes else "missing",
        "generated_at": iso(at),
        "source": {"provider": "National Weather Service", "url": source_url, "grid_id": grid_id, "updated_at": iso(update_time), "age_hours": round(age.total_seconds() / 3600, 2)},
        "applicable_region_ids": applicable_region_ids or [],
        "coverage": {"geometry": geometry, "description": "NWS GYX coastal grid cell; coverage is a model grid polygon, not a beach footprint."},
        "horizon_hours": horizon_hours,
        "lanes": lanes,
        "unsupported_fields": unsupported,
        "derived_indicators": derived,
        "limitations": "Wave height and period are native coastal-grid guidance. Directional, swell-partition, wind-wave and energy fields are shown only when the source provides them. No beach wave height, runup, setup, flood depth or impact score is derived.",
    }


def load(path: Path, at: dt.datetime | None = None) -> dict:
    at = at or dt.datetime.now(UTC).replace(microsecond=0)
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return unavailable("NWS grid capture is missing", at)
    except (OSError, json.JSONDecodeError):
        return unavailable("NWS grid capture is malformed", at)
    return parse(document, at)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = load(args.path)
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
