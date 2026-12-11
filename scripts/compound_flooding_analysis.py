#!/usr/bin/env python3
"""Bounded coincidence analysis for upstream and coastal observations.

This module deliberately stops short of a compound-flood model.  It checks
identity, units, timestamps and coverage, then withholds association metrics
until a configurable minimum sample is met.  Even a qualified association is
not a causal or predictive relationship.
"""
from __future__ import annotations

import datetime as dt
import math
from statistics import mean

UTC = dt.timezone.utc


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo else None


def _value(row: object, allowed_units: set[str]) -> tuple[dt.datetime, float] | None:
    if not isinstance(row, dict) or str(row.get("unit") or "") not in allowed_units:
        return None
    stamp = parse_time(row.get("valid_at"))
    try:
        value = float(row.get("value"))
    except (TypeError, ValueError):
        return None
    return (stamp, value) if stamp and math.isfinite(value) else None


def _correlation(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    xbar, ybar = mean(xs), mean(ys)
    numerator = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    xden = math.sqrt(sum((x - xbar) ** 2 for x in xs))
    yden = math.sqrt(sum((y - ybar) ** 2 for y in ys))
    return round(numerator / (xden * yden), 3) if xden and yden else None


def analyze(coastal_rows: list[dict], river_rows: list[dict], tolerance_minutes: int = 90, minimum_pairs: int = 10) -> dict:
    """Match coastal water levels to nearest Cornish discharge observations."""
    coastal = [_value(row, {"ft MLLW"}) for row in coastal_rows or []]
    coastal = [item for item in coastal if item]
    discharge = [_value(row, {"ft^3/s", "cfs"}) for row in river_rows or []]
    discharge = [item for item in discharge if item]
    pairs = []
    used_river_indices: set[int] = set()
    tolerance = dt.timedelta(minutes=max(1, int(tolerance_minutes)))
    for coastal_time, coastal_value in coastal:
        candidates = [(index, item) for index, item in enumerate(discharge) if index not in used_river_indices]
        nearest_index, nearest = min(candidates, key=lambda pair: abs(pair[1][0] - coastal_time), default=(None, None))
        if nearest and abs(nearest[0] - coastal_time) <= tolerance:
            used_river_indices.add(nearest_index)
            pairs.append({"coastal_at": coastal_time.isoformat().replace("+00:00", "Z"), "coastal_ft_mllw": coastal_value, "river_at": nearest[0].isoformat().replace("+00:00", "Z"), "discharge_cfs": nearest[1], "offset_minutes": round(abs(nearest[0] - coastal_time).total_seconds() / 60, 1)})
    result = {
        "schema_version": 1,
        "status": "exploratory" if len(pairs) >= minimum_pairs else "insufficient_sample",
        "pair_count": len(pairs),
        "minimum_pairs": minimum_pairs,
        "tolerance_minutes": tolerance_minutes,
        "pairs": pairs,
        "metrics": {},
        "limitation": "Upstream discharge and coastal water levels are different geographic measurements. This exploratory endpoint pairing does not account for river travel time, tidal phase, autocorrelation, or seasonal confounding; it is not causation, an estuary boundary condition, or a property-impact forecast.",
    }
    if len(pairs) >= minimum_pairs:
        xs = [row["discharge_cfs"] for row in pairs]
        ys = [row["coastal_ft_mllw"] for row in pairs]
        result["metrics"] = {"pearson_r": _correlation(xs, ys), "coastal_mean_ft_mllw": round(mean(ys), 3), "discharge_mean_cfs": round(mean(xs), 3)}
    else:
        result["reason"] = "Fewer than the minimum matched pairs; association metrics withheld."
    return result
