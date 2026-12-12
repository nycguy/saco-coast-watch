#!/usr/bin/env python3
"""Validate the permission-cleared IMPACT-002 observation contract."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "research/impact-002/IMPACT-002-EVENT-OBSERVATIONS.json"
PROTOCOL = ROOT / "research/impact-002/IMPACT-002-VALIDATION-PROTOCOL.json"


def load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def validate() -> list[str]:
    document = load(OBS)
    protocol = load(PROTOCOL)
    errors: list[str] = []
    events = {event["event_id"]: event for event in document["events"]}
    observations = {row["observation_id"]: row for row in document["observations"]}
    if len(events) != 2 or len(observations) != 4:
        errors.append("expected two events and four observations")
    if document["vertical_reference_policy"].lower().find("no conversion") < 0:
        errors.append("vertical conversion policy is not explicit")
    for row in observations.values():
        if row["event_id"] not in events:
            errors.append(f"orphan observation {row['observation_id']}")
        if row["vertical_datum"] != "NAVD88" or row["units"] != "ft":
            errors.append(f"non-NAVD88 observation {row['observation_id']}")
        if not (-90 <= row["latitude"] <= 90 and -180 <= row["longitude"] <= 180):
            errors.append(f"invalid coordinates {row['observation_id']}")
        if row["validation_eligible"] and not row["source_record"]:
            errors.append(f"eligible observation lacks source record {row['observation_id']}")
    referenced = {oid for event in events.values() for oid in event["observation_ids"]}
    if referenced != set(observations):
        errors.append("event/observation references are not bijective")
    partitions = protocol["partitions"]
    if set(partitions["calibration_candidate"]) & set(partitions["held_out_validation_candidate"]):
        errors.append("calibration and held-out event partitions overlap")
    if set(partitions["held_out_validation_candidate"]) - set(events):
        errors.append("held-out partition references unknown event")
    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: IMPACT-002 event observations, datum policy, joins and partitions validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
