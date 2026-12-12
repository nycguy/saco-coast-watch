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


def threshold_contingency(pairs: list[dict], threshold: float) -> dict:
    """Return descriptive threshold counts; callers must supply compatible units."""
    if not isinstance(threshold, (int, float)) or not math.isfinite(threshold):
        return {"status": "unavailable", "reason": "invalid_threshold"}
    eligible = [pair for pair in pairs if isinstance(pair.get("forecast_value"), (int, float)) and isinstance(pair.get("observation_value"), (int, float))]
    hits = sum(pair["forecast_value"] >= threshold and pair["observation_value"] >= threshold for pair in eligible)
    false_alarms = sum(pair["forecast_value"] >= threshold and pair["observation_value"] < threshold for pair in eligible)
    misses = sum(pair["forecast_value"] < threshold and pair["observation_value"] >= threshold for pair in eligible)
    correct_negatives = sum(pair["forecast_value"] < threshold and pair["observation_value"] < threshold for pair in eligible)
    positives = hits + misses
    predicted = hits + false_alarms
    return {"status": "descriptive_only", "threshold": float(threshold), "sample_count": len(eligible), "hits": hits, "false_alarms": false_alarms, "misses": misses, "correct_negatives": correct_negatives, "hit_rate": round(hits / positives, 6) if positives else None, "false_alarm_rate": round(false_alarms / predicted, 6) if predicted else None}


def peak_metrics(pairs: list[dict]) -> dict:
    """Compare event peaks only when an explicit event_id was supplied."""
    groups = defaultdict(list)
    for pair in pairs:
        event_id = pair.get("event_id")
        if isinstance(event_id, str) and event_id.strip():
            groups[event_id].append(pair)
    if not groups:
        return {"status": "insufficient_sample", "reason": "explicit_event_id_required", "event_count": 0, "events": []}
    events = []
    for event_id, event_pairs in sorted(groups.items()):
        forecast_peak = max(event_pairs, key=lambda pair: pair["forecast_value"])
        observed_peak = max(event_pairs, key=lambda pair: pair["observation_value"])
        observed_at = parse_time(observed_peak.get("observed_at"))
        valid_at = parse_time(forecast_peak.get("valid_at"))
        events.append({"event_id": event_id, "sample_count": len(event_pairs), "forecast_peak": forecast_peak["forecast_value"], "observed_peak": observed_peak["observation_value"], "peak_magnitude_error": round(forecast_peak["forecast_value"] - observed_peak["observation_value"], 6), "peak_timing_error_minutes": round((valid_at - observed_at).total_seconds() / 60, 3) if valid_at and observed_at else None})
    return {"status": "descriptive_only", "event_count": len(events), "events": events, "limitations": "Event peaks are not independent skill evidence without an out-of-sample event split."}


def verify(forecasts: list[dict], observations: list[dict], *, tolerance_minutes: int = 5, minimum_independent_days: int = 30) -> dict:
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
    errors = [pair["forecast_value"] - pair["observation_value"] for pair in pairs]
    error_mean = sum(errors) / len(errors) if errors else None
    error_sd = math.sqrt(sum((error - error_mean) ** 2 for error in errors) / (len(errors) - 1)) if len(errors) > 1 else None
    qualification = "insufficient_sample" if independent_days < minimum_independent_days else "exploratory_review_required"
    return {"schema_version": 1, "status": "available" if pairs else "collecting", "display_status": qualification, "coverage": {"forecast_run_count": len(forecasts) if isinstance(forecasts, list) else 0, "eligible_run_count": eligible_runs, "observation_count": len(observations) if isinstance(observations, list) else 0, "matched_pair_count": len(pairs), "independent_day_count": independent_days, "rejection_counts": dict(sorted(rejection_counts.items()))}, "metrics": {"overall": overall, "by_lead_bin": by_bin}, "uncertainty": {"method": "descriptive_iid_error_summary", "error_sd": round(error_sd, 6) if error_sd is not None else None, "error_se": round(error_sd / math.sqrt(len(errors)), 6) if error_sd is not None else None, "independence_basis": "independent valid dates are reported separately; hourly pairs are not treated as independent events"}, "event_metrics": peak_metrics(pairs), "pairs": pairs, "limitations": "Pairs require source identity, station identity, geography, variable, unit, vertical datum and quality. Exploratory metrics are not operational forecast accuracy; serial hourly pairs are not independent samples."}
