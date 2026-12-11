#!/usr/bin/env python3
"""Build a source-aware coastal intelligence snapshot.

This is an interpretation layer over already collected public data.  It does
not create a beach wave forecast.  Offshore buoy measurements, the regional
NWS surf product, and the point-specific Camp Ellis RR9 guidance stay visibly
separate.  The location profiles are qualitative geographic context only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from build_river_context import build as build_river_context
from build_beach_geometry import load as load_beach_geometry
from build_wave_intelligence import load as load_wave_intelligence

SOURCE_URLS = {
    "ndbc_44007": "https://www.ndbc.noaa.gov/station_page.php?station=44007",
    "nws_surf": "https://forecast.weather.gov/product.php?site=GYX&product=SRF&issuedby=GYX",
    "nws_rr9": "https://forecast.weather.gov/product.php?issuedby=GYX&product=RR9&site=GYX",
    "mgs_camp_ellis": "https://www.maine.gov/DACF/mgs/hazards/erosion/campellis.htm",
    "mgs_beach_mapping": "https://mobile.maine.gov/dacf/mgs/hazards/beach_mapping/faq.htm",
    "noaa_coops": "https://tidesandcurrents.noaa.gov/",
    "usgs_cornish": "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items",
    "nws_wave_grid": "https://api.weather.gov/gridpoints/GYX/70,49",
}


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(UTC) if parsed.tzinfo else None
    except ValueError:
        return None


def iso(value: dt.datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def number(value: object, low: float | None = None, high: float | None = None) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(parsed):
        return None
    if low is not None and parsed < low:
        return None
    if high is not None and parsed > high:
        return None
    return parsed


def read_json(path: Path) -> tuple[dict, str | None]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}, "missing"
    except (OSError, json.JSONDecodeError):
        return {}, "malformed"
    return (value, None) if isinstance(value, dict) else ({}, "malformed")


BEACHES = [
    {
        "id": "camp_ellis", "name": "Camp Ellis", "setting": "Saco River mouth / open Atlantic edge",
        "orientation": "Open ocean-facing shoreline with local jetty and inlet geometry.",
        "exposure_context": "Maine Geological Survey documents jetty, reflected-wave, and offshore-bathymetry effects here. Conditions can change over short distances near the river mouth.",
        "qualifier": "Use the NWS Camp Ellis point forecast for its stated location only; it is not a property-depth forecast.",
    },
    {
        "id": "ferry_beach", "name": "Ferry Beach", "setting": "Saco Bay sandy shoreline",
        "orientation": "Bay-facing sandy shoreline south of the Saco River mouth.",
        "exposure_context": "Wave approach, beach profile, tide stage, and sheltering by the bay shape conditions; no validated point-specific impact model is published here.",
        "qualifier": "Camp Ellis guidance should not be relabeled as Ferry Beach conditions.",
    },
    {
        "id": "bay_view_beach", "name": "Bay View Beach", "setting": "Inner Saco Bay shoreline",
        "orientation": "Bay-facing shoreline with exposure that varies by incoming direction and water level.",
        "exposure_context": "The bay can shelter some wave approaches while still allowing elevated water levels and long-period energy to reach the shore.",
        "qualifier": "No quantitative Bay View wave, runup, or flood-depth forecast is claimed.",
    },
    {
        "id": "kinney_shores", "name": "Kinney Shores", "setting": "Saco Bay sandy shoreline",
        "orientation": "Open bay beach; effective exposure changes with wave direction and tide stage.",
        "exposure_context": "Nearby shorelines do not share one water depth, slope, or sheltering geometry, so a regional product cannot determine the local breaking wave.",
        "qualifier": "Treat observations and official alerts as regional context, not a parcel-level rating.",
    },
    {
        "id": "ocean_park", "name": "Ocean Park", "setting": "Outer Saco Bay shoreline",
        "orientation": "More ocean-facing than inner-bay locations, with local shoreline and inlet geometry.",
        "exposure_context": "Outer-bay wave approach and tide timing may produce different impacts from protected inner-bay beaches during the same storm.",
        "qualifier": "No beach-specific wave height is inferred from buoy 44007.",
    },
    {
        "id": "old_orchard_beach", "name": "Old Orchard Beach", "setting": "Outer Saco Bay oceanfront",
        "orientation": "Broad ocean-facing beach on the outer bay.",
        "exposure_context": "Shoreline orientation, nearshore bathymetry, beach slope, and the pier/shoreline geometry can change how waves transform before reaching shore.",
        "qualifier": "A camera view is visual context only and is not a measured wave or water-level observation.",
    },
    {
        "id": "pine_point", "name": "Pine Point", "setting": "Scarborough / northern Saco Bay shoreline",
        "orientation": "Outer-bay shoreline near tidal-inlet and headland geometry.",
        "exposure_context": "Inlet and headland sheltering can differ from the central bay even when the same offshore swell is present.",
        "qualifier": "No erosion, overwash, or flood-depth score is assigned.",
    },
    {
        "id": "scarborough_beach", "name": "Scarborough Beach", "setting": "Open Atlantic beach",
        "orientation": "Open ocean-facing shoreline outside the inner Saco Bay setting.",
        "exposure_context": "An open approach can preserve more wave energy than a sheltered bay segment, but the result depends on wave direction, period, tide, and local profile.",
        "qualifier": "Regional surf guidance may cover this area broadly and does not measure an individual beach section.",
    },
    {
        "id": "higgins_beach", "name": "Higgins Beach", "setting": "Cape Elizabeth / open Atlantic shoreline",
        "orientation": "Open Atlantic beach near inlet and headland geometry.",
        "exposure_context": "Headlands, tidal inlets, and nearshore depth can refract or shelter waves differently from Saco Bay beaches.",
        "qualifier": "No direct transfer of Camp Ellis or Portland thresholds is valid here.",
    },
    {
        "id": "hampton_beach", "name": "Hampton Beach, New Hampshire", "setting": "Open Atlantic shoreline",
        "orientation": "Open ocean-facing beach with different regional shoreline and bathymetric setting from Saco Bay.",
        "exposure_context": "Hampton can experience substantial wave impacts when an open approach, long-period swell, tide, surge, setup, and runup align, even if inner Saco Bay is partly sheltered. The reverse can occur when Saco River-mouth or bay geometry focuses local water and wave energy.",
        "qualifier": "The comparison is qualitative; this snapshot does not estimate Hampton wave height, runup, or flood depth.",
    },
]


def energy_proxy_kw_m(height_ft: object, period_s: object) -> float | None:
    """Approximate deep-water wave-energy flux using a proxy period.

    NDBC's dominant/average period is not a full spectral energy period, so the
    value is explicitly a relative offshore indicator rather than a nearshore
    energy or beach-impact estimate.
    """
    height = number(height_ft, 0.01, 100)
    period = number(period_s, 0.01, 60)
    if height is None or period is None:
        return None
    return round(0.49 * (height * 0.3048) ** 2 * period, 1)


def source_status(name: str, status: str, detail: str, url: str) -> dict:
    return {"name": name, "status": status, "detail": detail, "url": url}


def offshore_observation(wind: dict, at: dt.datetime) -> tuple[dict, dict]:
    station = (wind.get("stations") or {}).get("44007") or {}
    observed = parse_time(station.get("wave_observed_at") or station.get("observed_at"))
    height = number(station.get("wave_height_ft"), 0, 100)
    dominant = number(station.get("dominant_period_sec"), 0, 60)
    average = number(station.get("average_period_sec"), 0, 60)
    direction = number(station.get("wave_direction_deg"), 0, 360)
    if not observed or height is None:
        return {"status": "unavailable", "station": "NDBC 44007", "observed_at": None, "significant_wave_height_ft": None, "dominant_period_sec": None, "average_period_sec": None, "incoming_direction_deg": None, "relative_energy_proxy_kw_m": None, "coverage": "No recent usable offshore wave observation was published."}, source_status("NDBC 44007 offshore wave observation", "missing", "No current significant wave-height measurement was reported.", SOURCE_URLS["ndbc_44007"])
    stale = (at - observed).total_seconds() > 90 * 60 or (observed - at).total_seconds() > 10 * 60
    status = "stale" if stale else "available"
    return {
        "status": status, "station": "NDBC 44007", "observed_at": iso(observed),
        "significant_wave_height_ft": round(height, 1), "dominant_period_sec": round(dominant, 1) if dominant is not None else None,
        "average_period_sec": round(average, 1) if average is not None else None,
        "incoming_direction_deg": round(direction) if direction is not None else None,
        "relative_energy_proxy_kw_m": energy_proxy_kw_m(height, average or dominant),
        "coverage": "Offshore observation; not a breaking-wave measurement at any beach.",
    }, source_status("NDBC 44007 offshore wave observation", status, "Recent observation." if status == "available" else "Observation is older than 90 minutes.", SOURCE_URLS["ndbc_44007"])


def forecast_windows(hazards: dict, rr9: dict, at: dt.datetime) -> list[dict]:
    series = []
    for row in rr9.get("series") or []:
        stamp = parse_time(row.get("time"))
        value = number(row.get("total_water_ft_mllw"), -20, 40)
        if stamp and value is not None and stamp > at - dt.timedelta(minutes=10) and stamp <= at + dt.timedelta(hours=72):
            series.append((stamp, value))
    surf = hazards.get("surf") or {}
    surf_height = number(surf.get("max_surf_height_ft"), 0, 100)
    out = []
    for hours in (24, 72):
        values = [(stamp, value) for stamp, value in series if stamp <= at + dt.timedelta(hours=hours)]
        peak = max(values, key=lambda item: item[1]) if values else (None, None)
        out.append({
            "window": f"next_{hours}h", "hours": hours,
            "camp_ellis_total_water_peak_ft_mllw": round(peak[1], 2) if peak[1] is not None else None,
            "camp_ellis_peak_at": iso(peak[0]) if peak[0] else None,
            "nws_coastal_york_surf_max_ft": round(surf_height, 1) if surf_height is not None else None,
            "surf_period_sec": None, "incoming_direction_deg": None,
            "coverage": "Camp Ellis has hourly RR9 coverage where future values exist. Coastal York surf height is an area product whose exact hourly timing is not exposed by this parser; no timing is invented.",
        })
    return out


def timeline(hazards: dict, at: dt.datetime) -> list[dict]:
    windows = ((hazards.get("event_state") or {}).get("coastal_impact") or {}).get("windows") or []
    result = []
    for window in windows:
        start = parse_time(window.get("window_start")); end = parse_time(window.get("window_end"))
        if not start or not end or end < at - dt.timedelta(minutes=10) or start > at + dt.timedelta(hours=72):
            continue
        drivers = []
        for label, value, unit, source in (
            ("Astronomical high tide", window.get("astronomical_ft"), " ft MLLW", "NOAA CO-OPS prediction"),
            ("NOAA modeled water level", window.get("modeled_total_ft"), " ft MLLW", "NOAA model guidance"),
            ("Wind toward shore", window.get("onshore_component_mph"), " mph", "Derived from NWS wind guidance"),
            ("Regional surf guidance", window.get("surf_context_ft"), " ft", "NWS Coastal York Surf Zone Forecast"),
        ):
            numeric = number(value)
            if numeric is not None:
                drivers.append({"label": label, "value": f"{numeric:.1f}{unit}", "source": source})
        if not drivers:
            continue
        result.append({
            "start": iso(start), "end": iso(end), "high_tide_at": window.get("high_tide_at"),
            "driver_count": len(drivers), "drivers": drivers,
            "interpretation": "Multiple forecast drivers overlap; exposure may be greater during this window." if len(drivers) >= 2 else "One forecast driver is available in this window.",
            "basis": "Coincident official observations/predictions and model guidance; this is not a composite risk score or beach-specific impact forecast.",
        })
    return sorted(result, key=lambda item: item["start"])


def unified_outlook(wind: dict, hazards: dict, rr9: dict, at: dt.datetime) -> dict:
    """Create a display-only outlook from native source times.

    The outlook deliberately keeps observation, point forecast and regional
    guidance in separate lanes.  A missing regional timestamp is represented by
    an empty lane with a limitation, never by invented hourly surf values.
    """
    horizon_end = at + dt.timedelta(hours=72)
    rr9_points = []
    raw_points = []
    for row in rr9.get("series") or []:
        stamp = parse_time(row.get("time"))
        value = number(row.get("total_water_ft_mllw"), -20, 40)
        if stamp and value is not None and at - dt.timedelta(minutes=10) < stamp <= horizon_end:
            raw_points.append((stamp, value))
    raw_points.sort(key=lambda item: item[0])
    for index, (stamp, value) in enumerate(raw_points):
        next_stamp = raw_points[index + 1][0] if index + 1 < len(raw_points) else None
        valid_end = next_stamp if next_stamp and next_stamp - stamp <= dt.timedelta(hours=2) else None
        point = {"valid_at": iso(stamp), "value": round(value, 2), "unit": "ft MLLW", "source_type": "official_forecast"}
        if valid_end:
            point["valid_end"] = iso(valid_end)
        rr9_points.append(point)

    station = (wind.get("stations") or {}).get("44007") or {}
    observed = parse_time(station.get("wave_observed_at") or station.get("observed_at"))
    wave_height = number(station.get("wave_height_ft"), 0, 100)
    observation_points = []
    if observed and wave_height is not None:
        observation_points.append({
            "valid_at": iso(observed), "value": round(wave_height, 1), "unit": "ft significant wave height",
            "source_type": "offshore_observation", "coverage": "Offshore buoy observation; not a beach breaking-wave measurement.",
        })

    surf = hazards.get("surf") or {}
    surf_available = number(surf.get("max_surf_height_ft"), 0, 100) is not None
    lanes = [
        {
            "id": "camp_ellis_rr9", "label": "Camp Ellis RR9 Total Water", "source_type": "official_forecast",
            "status": "available" if rr9_points and rr9.get("source_status", {}).get("status") == "available" else "unavailable",
            "unit": "ft MLLW", "points": rr9_points,
            "limitation": "Point-specific NWS total-water guidance; it is not a beach observation or component decomposition.",
        },
        {
            "id": "ndbc_44007", "label": "NDBC 44007 Offshore Observation", "source_type": "offshore_observation",
            "status": "available" if observation_points else "unavailable", "unit": "ft significant wave height",
            "points": observation_points,
            "limitation": "Offshore observation; not a breaking-wave measurement at an individual beach.",
        },
        {
            "id": "coastal_york_surf", "label": "NWS Coastal York Surf Guidance", "source_type": "regional_guidance",
            "status": "available" if surf_available else "unavailable", "unit": "regional surf height",
            "points": [],
            "limitation": "Regional product has no exposed hourly timing in this parser; no timing is invented.",
        },
    ]
    horizons = []
    for hours in (24, 72):
        end = at + dt.timedelta(hours=hours)
        horizons.append({
            "id": f"next_{hours}h", "start": iso(at), "end": iso(end),
            "lane_ids": [lane["id"] for lane in lanes],
            "basis": "Native source timestamps; lanes are not averaged or combined into a risk score.",
        })
    return {
        "schema_version": 1, "time_basis": "UTC storage; local display may use Eastern Time",
        "generated_at": iso(at), "horizons": horizons, "lanes": lanes,
        "limitations": "Gaps remain gaps. Conflicting products remain separate. Missing data is unavailable, not zero risk.",
    }


def build(data_dir: Path = ROOT / "data", at: dt.datetime | None = None) -> dict:
    at = at or dt.datetime.now(UTC).replace(microsecond=0)
    wind, wind_error = read_json(data_dir / "wind.json")
    hazards, hazards_error = read_json(data_dir / "hazards.json")
    rr9, rr9_error = read_json(data_dir / "wave-runup.json")
    river_context = build_river_context(data_dir / "river-context.json", at)
    wave_forecast = load_wave_intelligence(data_dir / "wave-intelligence.json", at)
    geometry_context = load_beach_geometry(data_dir / "map-layers/mgs-shoreline-saco-bay.geojson")
    offshore, offshore_source = offshore_observation(wind, at)
    surf = hazards.get("surf") or {}
    surf_height = number(surf.get("max_surf_height_ft"), 0, 100)
    sources = [offshore_source]
    if hazards_error:
        sources.append(source_status("NWS Coastal York Surf Zone Forecast", hazards_error, "Hazard snapshot is unavailable.", SOURCE_URLS["nws_surf"]))
    elif surf_height is None:
        sources.append(source_status("NWS Coastal York Surf Zone Forecast", "missing", "No usable regional surf height was published.", SOURCE_URLS["nws_surf"]))
    else:
        sources.append(source_status("NWS Coastal York Surf Zone Forecast", "available", "Regional surf guidance; exact beach timing is not represented here.", SOURCE_URLS["nws_surf"]))
    if rr9_error or rr9.get("source_status", {}).get("status") != "available":
        sources.append(source_status("NWS Gray Camp Ellis RR9", "unavailable" if rr9_error else rr9.get("source_status", {}).get("status", "missing"), "Official point forecast is unavailable.", SOURCE_URLS["nws_rr9"]))
    else:
        sources.append(source_status("NWS Gray Camp Ellis RR9", "available", "Official hourly total-water forecast at the Camp Ellis point.", SOURCE_URLS["nws_rr9"]))
    sources.append(source_status(
        "USGS Saco River at Cornish",
        "available" if river_context.get("status") == "available" else "unavailable",
        river_context.get("reason") or "Bounded upstream observations; stage datum remains station-native.",
        SOURCE_URLS["usgs_cornish"],
    ))
    sources.append(source_status(
        "NWS GYX/70,49 coastal grid wave guidance",
        wave_forecast.get("status", "unavailable"),
        "Native wave-height and period intervals; direction and component fields remain unavailable when not supplied." if wave_forecast.get("lanes") else wave_forecast.get("reason", "No usable coastal-grid wave guidance was captured."),
        SOURCE_URLS["nws_wave_grid"],
    ))
    return {
        "schema_version": 1, "generated_at": iso(at),
        "sources": sources,
        "offshore_observation": offshore,
        "forecast_windows": forecast_windows(hazards, rr9, at),
        "impact_timeline": timeline(hazards, at),
        "outlook": unified_outlook(wind, hazards, rr9, at),
        "river_context": river_context,
        "wave_forecast": wave_forecast,
        "geometry_context": geometry_context,
        "locations": BEACHES,
        "comparison": {
            "headline": "Nearby beaches can respond differently to the same storm.",
            "explanation": "Wave approach direction, period, shoreline orientation, nearshore bathymetry, beach slope, jetties or headlands, tide stage, surge, setup, and runup all matter. SacoCast has not validated a quantitative beach-to-beach model, so these are qualitative geographic explanations—not hazard ratings.",
            "hampton_vs_saco_bay": "Hampton Beach is an open Atlantic shoreline with a different coastal setting from sheltered or jetty-influenced parts of Saco Bay. A long-period, onshore storm can preserve more wave energy at Hampton, while river-mouth or bay geometry can focus impacts locally in Saco Bay during another event.",
        },
        "methodology": {
            "observations": "NDBC 44007 significant wave height, periods, and direction remain offshore observations.",
            "forecast": "NWS Coastal York surf guidance remains regional; NWS RR9 remains Camp Ellis point-specific total-water guidance in ft MLLW. Optional NWS GYX/70,49 wave guidance preserves native height/period intervals and is not a beach forecast.",
            "energy": "Relative offshore proxy proportional to significant wave height squared times a reported period; it is not a measured nearshore energy flux.",
            "missing_data": "Missing, stale, malformed, or unsupported inputs are unavailable and never interpreted as zero risk.",
            "thresholds": "Portland 12/13/14 ft MLLW thresholds are not applied to Camp Ellis or other beaches.",
            "river": "USGS Cornish discharge and station-gage stage are upstream context only; no estuary or coastal impact is inferred.",
            "wave_grid": "NWS GYX/70,49 wave height and period are coastal-grid guidance. Directional, swell-partition, wind-wave and energy fields are unavailable unless the source supplies them; no beach transformation is calculated.",
            "geometry": geometry_context.get("method") or geometry_context.get("reason", "Surveyed shoreline geometry is unavailable."),
            "sources": [SOURCE_URLS[key] for key in ("mgs_camp_ellis", "mgs_beach_mapping", "noaa_coops", "usgs_cornish")],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "data/coastal-intelligence.json")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(build(args.data_dir), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
