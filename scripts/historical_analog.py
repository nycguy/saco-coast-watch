#!/usr/bin/env python3
"""Rank historical events by transparent feature distance.

This is a research prototype, not a probability or damage model. The input
must contain a target object and a list of historical event objects, each with
the same numeric feature names. Features absent from either side are reported
as unavailable and do not contribute to a rank. Scales are supplied explicitly
so the caller can document the units and scientific basis for each comparison.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def rank_analogs(target: dict[str, Any], events: list[dict[str, Any]], scales: dict[str, float]) -> list[dict[str, Any]]:
    """Return comparable events ordered by mean scaled absolute distance."""
    ranked = []
    for event in events:
        contributions = {}
        for feature, scale in scales.items():
            if scale <= 0:
                raise ValueError(f"scale must be positive: {feature}")
            left, right = target.get(feature), event.get(feature)
            if left is None or right is None:
                continue
            if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
                continue
            if not math.isfinite(float(left)) or not math.isfinite(float(right)):
                continue
            contributions[feature] = abs(float(left) - float(right)) / scale
        if not contributions:
            continue
        ranked.append(
            {
                "event_id": event.get("event_id"),
                "comparable_feature_count": len(contributions),
                "mean_scaled_absolute_distance": sum(contributions.values()) / len(contributions),
                "feature_distances": contributions,
                "historical_event": event,
            }
        )
    return sorted(ranked, key=lambda item: (item["mean_scaled_absolute_distance"], item["event_id"] or ""))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON containing target, events and positive feature scales")
    parser.add_argument("--output", type=Path, help="optional JSON output path")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text())
    result = {
        "schema_version": 1,
        "method": "mean scaled absolute distance; no probability or impact inference",
        "target": payload["target"],
        "scales": payload["scales"],
        "ranked_events": rank_analogs(payload["target"], payload["events"], payload["scales"]),
    }
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

