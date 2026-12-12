#!/usr/bin/env python3
"""Match issued forecast points with compatible observations.

The result always reports coverage. Metrics are tagged exploratory until a
predeclared independent-day threshold is met; no statistic is an operational
accuracy claim by itself.
"""
from __future__ import annotations

import datetime as dt
import math
from collections import defaultdict

UTC = dt.timezone.utc
LEAD_BINS = ((0, 6), (6, 12), (12, 24), (24, 48), (48, 72), (72, 10_000))


def parse_time(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        value = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return value.astimezone(UTC) if value.tzinfo else None


def lead_bin(hours: float) -> str:
    for lower, upper in LEAD_BINS:
        if lower <= hours < upper:
            return f"{lower}-{upper if upper < 10000 else '+'}h"
    return "unavailable"


def compatible(forecast: dict, observation: dict) -> tuple[bool, str]:
    for field in ("geographic_id", "variable", "unit", "vertical_datum"):
        if forecast.get(field) != observation.get(field):
            return False, f"{field}_mismatch"
    forecast_source = forecast.get("source_identity") or forecast.get("provenance", {}).get("provider")
    observation_source = observation.get("source_identity") or observation.get("source")
    if not isinstance(forecast_source, str) or not forecast_source.strip():
        return False, "forecast_source_identity_missing"
    if not isinstance(observation_source, str) or not observation_source.strip():
        return False, "observation_source_identity_missing"
    if not isinstance(forecast.get("station_identity") or forecast.get("geographic_id"), str):
        return False, "forecast_station_identity_missing"
    if not isinstance(observation.get("station_id"), str) or not observation["station_id"].strip():
        return False, "observation_station_identity_missing"
    if observation.get("quality_status") in {"bad", "reject", "missing"}:
        return False, "observation_quality_excluded"
    return True, "compatible"


def _metrics(pairs: list[dict]) -> dict:
    errors = [pair["forecast_value"] - pair["observation_value"] for pair in pairs]
    absolute = [abs(error) for error in errors]
    return {"sample_count": len(pairs), "mae": round(sum(absolute) / len(absolute), 6), "rmse": round(math.sqrt(sum(error * error for error in errors) / len(errors)), 6), "mean_bias": round(sum(errors) / len(errors), 6)} if pairs else {"sample_count": 0, "mae": None, "rmse": None, "mean_bias": None}


def _normal_interval(values: list[float]) -> list[float] | None:
    """Deterministic descriptive 95% interval; never a population claim."""
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    half_width = 1.96 * math.sqrt(variance / len(values))
    return [round(mean - half_width, 6), round(mean + half_width, 6)]


def _event_metrics(pairs: list[dict], threshold: float | None = None) -> dict:
    """Summarize run-level peaks and optional threshold contingency counts."""
    by_run = defaultdict(list)
    for pair in pairs:
        by_run[(pair.get("run_id"), pair.get("valid_at", "")[:10])].append(pair)
    events = []
    for (run_id, date), members in sorted(by_run.items()):
        forecast_peak = max(members, key=lambda item: item["forecast_value"])
        observed_peak = max(members, key=lambda item: item["observation_value"])
        events.append({
            "run_id": run_id, "date": date,
            "forecast_peak": forecast_peak["forecast_value"],
            "observation_peak": observed_peak["observation_value"],
            "peak_error": round(forecast_peak["forecast_value"] - observed_peak["observation_value"], 6),
            "peak_timing_error_hours": round((parse_time(forecast_peak["valid_at"]) - parse_time(observed_peak["observed_at"])).total_seconds() / 3600, 6),
        })
    result = {"event_count": len(events), "events": events, "peak_magnitude_mae": None, "peak_timing_mae_hours": None, "contingency": None}
    if events:
        result["peak_magnitude_mae"] = round(sum(abs(event["peak_error"]) for event in events) / len(events), 6)
        result["peak_timing_mae_hours"] = round(sum(abs(event["peak_timing_error_hours"]) for event in events) / len(events), 6)
    if threshold is not None:
        hits = false_alarms = misses = correct_negatives = 0
        for pair in pairs:
            forecast_event = pair["forecast_value"] >= threshold
            observed_event = pair["observation_value"] >= threshold
            if forecast_event and observed_event: hits += 1
            elif forecast_event: false_alarms += 1
            elif observed_event: misses += 1
            else: correct_negatives += 1
        result["contingency"] = {"threshold": threshold, "hits": hits, "false_alarms": false_alarms, "misses": misses, "correct_negatives": correct_negatives}
    return result


def verify(forecasts: list[dict], observations: list[dict], *, tolerance_minutes: int = 5, minimum_independent_days: int = 30, threshold: float | None = None) -> dict:
    by_key = defaultdict(list)
    for observation in observations if isinstance(observations, list) else []:
        observed_at = parse_time(observation.get("observed_at")) if isinstance(observation, dict) else None
        if observed_at:
            by_key[(observation.get("geographic_id"), observation.get("variable"), observation.get("unit"), observation.get("vertical_datum"))].append((observed_at, observation))
    pairs, rejection_counts = [], defaultdict(int)
    seen = set()
    eligible_runs = 0
    for run in forecasts if isinstance(forecasts, list) else []:
        issued = parse_time(run.get("issued_at"))
        if not issued or run.get("capture_kind") != "realtime":
            rejection_counts["run_not_operationally_eligible"] += 1
            continue
        eligible_runs += 1
        key = (run.get("geographic_id"), run.get("variable"), run.get("unit"), run.get("vertical_datum"))
        for point in run.get("points") or []:
            valid_at = parse_time(point.get("valid_at"))
            forecast_value = point.get("value")
            if not valid_at or not isinstance(forecast_value, (int, float)) or not math.isfinite(forecast_value):
                rejection_counts["invalid_forecast_point"] += 1
                continue
            valid_end = parse_time(point.get("valid_end")) or valid_at
            candidates = [(at, item) for at, item in by_key.get(key, []) if (valid_at <= at < valid_end) or (valid_end == valid_at and abs((at - valid_at).total_seconds()) <= tolerance_minutes * 60)]
            if not candidates:
                rejection_counts["interval_observation_mismatch" if valid_end > valid_at else "missing_observation"] += 1
                continue
            observed_at, observation = min(candidates, key=lambda candidate: abs((candidate[0] - valid_at).total_seconds()))
            ok, reason = compatible(run, observation)
            if not ok:
                rejection_counts[reason] += 1
                continue
            pair_key = (run.get("product_id"), run.get("run_id"), valid_at.isoformat(), observation.get("station_id"))
            if pair_key in seen:
                rejection_counts["duplicate_pair"] += 1
                continue
            seen.add(pair_key)
            lead_hours = (valid_at - issued).total_seconds() / 3600
            if lead_hours < 0:
                rejection_counts["negative_lead"] += 1
                continue
            pairs.append({"run_id": run.get("run_id"), "product_id": run.get("product_id"), "issued_at": issued.isoformat().replace("+00:00", "Z"), "valid_at": valid_at.isoformat().replace("+00:00", "Z"), "valid_end": valid_end.isoformat().replace("+00:00", "Z"), "observed_at": observed_at.isoformat().replace("+00:00", "Z"), "lead_hours": round(lead_hours, 3), "lead_bin": lead_bin(lead_hours), "forecast_value": float(forecast_value), "observation_value": float(observation.get("value")), "forecast_source_identity": run.get("source_identity") or run.get("provenance", {}).get("provider"), "observation_source_identity": observation.get("source_identity") or observation.get("source"), "forecast_station_identity": run.get("station_identity") or run.get("geographic_id"), "station_id": observation.get("station_id")})
    by_bin = {}
    for label in sorted({pair["lead_bin"] for pair in pairs}):
        by_bin[label] = _metrics([pair for pair in pairs if pair["lead_bin"] == label])
    independent_days = len({pair["valid_at"][:10] for pair in pairs})
    overall = _metrics(pairs)
    qualification = "insufficient_sample" if independent_days < minimum_independent_days else "exploratory_review_required"
    errors = [pair["forecast_value"] - pair["observation_value"] for pair in pairs]
    return {"schema_version": 1, "status": "available" if pairs else "collecting", "display_status": qualification, "coverage": {"forecast_run_count": len(forecasts) if isinstance(forecasts, list) else 0, "eligible_run_count": eligible_runs, "observation_count": len(observations) if isinstance(observations, list) else 0, "matched_pair_count": len(pairs), "independent_day_count": independent_days, "rejection_counts": dict(sorted(rejection_counts.items()))}, "metrics": {"overall": overall, "by_lead_bin": by_bin, "event": _event_metrics(pairs, threshold), "uncertainty": {"mean_error_95ci": _normal_interval(errors), "method": "normal approximation over paired rows; descriptive only", "status": qualification}}, "pairs": pairs, "limitations": "Pairs require source identity, station identity, geography, variable, unit, vertical datum and quality. Exploratory metrics are not operational forecast accuracy; serial hourly pairs are not independent samples. Event peaks and threshold counts remain descriptive until the independent-day and out-of-sample gates are met."}
