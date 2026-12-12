#!/usr/bin/env python3
"""Derive compact, station-scoped historical products from qualified events.

The input is the already retained NOAA CO-OPS event library.  This module does
not acquire data or fill gaps.  Threshold episodes use observed samples only,
keep the sample interval explicit, and keep astronomical predictions and
departures as separate evidence roles.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

UTC = dt.timezone.utc
STATION = "8418150"
THRESHOLDS = {"minor": 12.0, "moderate": 13.0, "major": 14.0}
QUALIFIED = {"v", "verified", "approved", "Approved"}


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def iso(value: dt.datetime | None) -> str | None:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z") if value else None


def finite(value: object) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def qualified_rows(event: dict) -> list[dict]:
    rows = []
    for row in event.get("water_level") or []:
        stamp = parse_time(row.get("observed_at"))
        value = finite(row.get("value_ft_mllw"))
        if stamp and value is not None and str(row.get("quality", "")).strip() in QUALIFIED:
            rows.append({"at": stamp, "value": value, "raw": row})
    return sorted(rows, key=lambda row: row["at"])


def interval_seconds(rows: list[dict]) -> int | None:
    gaps = [(b["at"] - a["at"]).total_seconds() for a, b in zip(rows, rows[1:])]
    gaps = [int(gap) for gap in gaps if gap > 0]
    # The shortest positive gap is the safest nominal cadence when a bounded
    # event window already contains an outage; using the median could absorb a
    # long missing-data gap and incorrectly bridge two episodes.
    return min(gaps) if gaps else None


def closest(rows: list[dict], stamp: dt.datetime, key: str) -> dict | None:
    candidates = []
    for row in rows:
        value = finite(row.get(key))
        when = parse_time(row.get("valid_at") or row.get("observed_at"))
        if when and value is not None:
            candidates.append((abs((when - stamp).total_seconds()), row))
    return min(candidates, key=lambda item: item[0])[1] if candidates else None


def episodes_for_event(event: dict) -> list[dict]:
    rows = qualified_rows(event)
    if not rows:
        return []
    interval = interval_seconds(rows)
    max_gap = max(interval * 2 if interval else 7200, 7200)
    tides = event.get("astronomical_tide") or []
    departures = event.get("departure") or []
    impacts = event.get("documented_impacts") or []
    result = []
    for severity, threshold in THRESHOLDS.items():
        current: list[dict] = []

        def finish() -> None:
            if not current:
                return
            peak = max(current, key=lambda row: row["value"])
            tide = closest(tides, peak["at"], "value_ft_mllw")
            departure = closest(departures, peak["at"], "departure_ft")
            high_tides = [row for row in tides if row.get("type") == "H" and parse_time(row.get("valid_at")) and current[0]["at"] <= parse_time(row.get("valid_at")) <= current[-1]["at"]]
            result.append({
                "id": f"{event.get('id', 'event')}:{severity}:{current[0]['at'].strftime('%Y%m%dT%H%MZ')}",
                "event_id": event.get("id"),
                "event_name": event.get("name"),
                "station_id": STATION,
                "datum": "MLLW",
                "severity": severity,
                "threshold_ft_mllw": threshold,
                "start_at": iso(current[0]["at"]),
                "end_at": iso(current[-1]["at"]),
                "peak_at": iso(peak["at"]),
                "peak_ft_mllw": round(peak["value"], 3),
                "sample_count": len(current),
                "sample_interval_seconds": interval,
                "sampled_duration_hours": round(len(current) * interval / 3600, 3) if interval else None,
                "astronomical_tide_at_peak_ft_mllw": round(finite(tide.get("value_ft_mllw")), 3) if tide and finite(tide.get("value_ft_mllw")) is not None else None,
                "departure_at_peak_ft": round(finite(departure.get("departure_ft")), 3) if departure and finite(departure.get("departure_ft")) is not None else None,
                "affected_high_tide_cycles": len(high_tides) if high_tides else None,
                "evidence": {
                    "observed": True,
                    "astronomical_prediction": bool(tide),
                    "departure": bool(departure),
                    "atmospheric_pressure": bool(event.get("air_pressure")),
                    "wind": bool(event.get("wind")),
                    "offshore_wave": (event.get("wave") or {}).get("status") == "available",
                    "river_discharge": (event.get("river") or {}).get("status") == "available",
                    "documented_impacts": bool(impacts),
                },
                "quality_state": "qualified_observed_samples",
                "limitations": [
                    "Individual threshold episode; not necessarily a storm.",
                    "Sampled duration uses a left-endpoint convention and does not interpolate crossings.",
                    "Missing observations terminate the episode; no gap is filled.",
                ],
            })

        for row in rows:
            above = row["value"] >= threshold
            if above and current and (row["at"] - current[-1]["at"]).total_seconds() > max_gap:
                finish()
                current = []
            if above:
                current.append(row)
            elif current:
                finish()
                current = []
        finish()
    return sorted(result, key=lambda row: (row["peak_at"], row["threshold_ft_mllw"]))


def build_catalog(library: dict, generated_at: str | None = None) -> dict:
    station = library.get("station") or {}
    if str(station.get("id")) != STATION or station.get("datum") != "MLLW":
        raise ValueError("historical library is not the Portland 8418150 MLLW product")
    events = [event for event in library.get("events") or [] if str(event.get("station")) == STATION and event.get("datum") == "MLLW"]
    qualified = [row for event in events for row in qualified_rows(event)]
    intervals = [interval_seconds(qualified_rows(event)) for event in events]
    intervals = [value for value in intervals if value]
    catalog = {
        "schema_version": 1,
        "product_id": "coastal-intelligence-platform",
        "catalog_id": "portland-threshold-episodes-v1",
        "generated_at": generated_at or library.get("generated_at"),
        "source": {"provider": "NOAA CO-OPS", "station_id": STATION, "datum": "MLLW", "role": "observed water-level event catalog", "library_id": library.get("library_id")},
        "thresholds_ft_mllw": THRESHOLDS,
        "coverage": {
            "event_count": len(events),
            "qualified_observation_count": len(qualified),
            "start_at": iso(min((row["at"] for row in qualified), default=None)),
            "end_at": iso(max((row["at"] for row in qualified), default=None)),
            "nominal_sample_interval_seconds": int(median(intervals)) if intervals else None,
            "quality_rule": "Only source rows with quality v/verified/approved enter the detector.",
        },
        "episodes": [episode for event in events for episode in episodes_for_event(event)],
        "methodology": "Episodes are station-scoped Portland observations. Threshold equality counts as above threshold. Gaps longer than two nominal intervals (minimum two hours) terminate an episode. No interpolation or cross-datum conversion is performed.",
        "limitations": ["Four bounded event windows are not a complete 2016-present catalog.", "Counts and durations are descriptive for the retained windows and must not be presented as climate trends.", "Camp Ellis native gage height is not used in this catalog."],
    }
    return catalog


def build_statistics(library: dict, catalog: dict) -> dict:
    rows = [row for event in library.get("events") or [] for row in qualified_rows(event)]
    annual = defaultdict(list)
    monthly = Counter()
    season = Counter()
    departure_values = []
    for event in library.get("events") or []:
        for row in qualified_rows(event):
            annual[str(row["at"].year)].append(row["value"])
            monthly[str(row["at"].month)] += 1
            season[("winter" if row["at"].month in {12, 1, 2} else "spring" if row["at"].month in {3, 4, 5} else "summer" if row["at"].month in {6, 7, 8} else "fall")] += 1
        for departure in event.get("departure") or []:
            value = finite(departure.get("departure_ft"))
            if value is not None:
                departure_values.append(value)
    episodes = catalog.get("episodes") or []
    annual_stats = {}
    for year, values in sorted(annual.items()):
        annual_stats[year] = {
            "maximum_observed_ft_mllw": round(max(values), 3),
            "qualified_observation_count": len(values),
            "threshold_episode_counts": {severity: sum(1 for item in episodes if item["peak_at"].startswith(year) and item["severity"] == severity) for severity in THRESHOLDS},
            "sampled_duration_hours": {severity: round(sum(item["sampled_duration_hours"] or 0 for item in episodes if item["peak_at"].startswith(year) and item["severity"] == severity), 3) for severity in THRESHOLDS},
        }
    return {
        "schema_version": 1,
        "product_id": "coastal-intelligence-platform",
        "statistics_id": "portland-historical-descriptive-v1",
        "source": catalog["source"],
        "observation_period": {"start_at": iso(min((row["at"] for row in rows), default=None)), "end_at": iso(max((row["at"] for row in rows), default=None))},
        "coverage": catalog["coverage"],
        "annual": annual_stats,
        "monthly_sample_counts": dict(sorted(monthly.items(), key=lambda item: int(item[0]))),
        "seasonal_sample_counts": dict(sorted(season.items())),
        "departure_summary_ft": {"sample_count": len(departure_values), "minimum": round(min(departure_values), 3) if departure_values else None, "maximum": round(max(departure_values), 3) if departure_values else None, "mean": round(sum(departure_values) / len(departure_values), 3) if departure_values else None},
        "thresholds_ft_mllw": THRESHOLDS,
        "limitations": ["Descriptive statistics over bounded retained event windows; not a long-term trend or return-period estimate.", "Annual counts are not comparable without complete annual coverage.", "Sampled durations retain missing-data gaps and do not interpolate threshold crossings."],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/historical-storms.json"))
    parser.add_argument("--catalog-output", type=Path, default=Path("data/historical-catalog.json"))
    parser.add_argument("--statistics-output", type=Path, default=Path("data/historical-statistics.json"))
    args = parser.parse_args()
    library = json.loads(args.input.read_text(encoding="utf-8"))
    catalog = build_catalog(library)
    statistics = build_statistics(library, catalog)
    args.catalog_output.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    args.statistics_output.write_text(json.dumps(statistics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"catalog": str(args.catalog_output), "statistics": str(args.statistics_output), "episodes": len(catalog["episodes"]), "qualified_observations": catalog["coverage"]["qualified_observation_count"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
