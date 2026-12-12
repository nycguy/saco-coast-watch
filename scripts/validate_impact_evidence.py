#!/usr/bin/env python3
"""Deterministic validation for the IMPACT-001 evidence library."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "research" / "impact-001"


def load(name: str):
    with (DATA / name).open(encoding="utf-8") as handle:
        return json.load(handle)


def validate() -> list[str]:
    records_doc = load("evidence-records.json")
    sources_doc = load("source-register.json")
    events_doc = load("event-dossiers.json")
    candidates_doc = load("calibration-candidates.json")
    manifest = load("evidence-manifest.json")

    errors: list[str] = []
    records = records_doc["records"]
    sources = sources_doc["sources"]
    events = events_doc["events"]
    source_ids = {item["source_id"] for item in sources}
    event_ids = {item["event_id"] for item in events}

    if len({item["record_id"] for item in records}) != len(records):
        errors.append("record_id values are not unique")
    if len(source_ids) != len(sources):
        errors.append("source_id values are not unique")
    if len(event_ids) != len(events):
        errors.append("event_id values are not unique")

    required_record_keys = {
        "record_id", "event_id", "source_ids", "place_name", "location_precision",
        "geometry", "event_date_start", "event_date_end", "time_precision", "timezone",
        "impact_type", "claim_class", "observation_status", "fact", "uncertainty",
        "confidence", "calibration_relevance", "rights_status",
    }
    for record in records:
        missing = required_record_keys - record.keys()
        if missing:
            errors.append(f"{record.get('record_id', '<unknown>')} missing {sorted(missing)}")
        if record["event_id"] not in event_ids:
            errors.append(f"{record['record_id']} references unknown event")
        unknown_sources = set(record["source_ids"]) - source_ids
        if unknown_sources:
            errors.append(f"{record['record_id']} references unknown sources {sorted(unknown_sources)}")
        if record["geometry"] is not None and not record["location_precision"]:
            errors.append(f"{record['record_id']} has geometry without location precision")
        if record["measurement"] is not None and not record["measurement"].get("unit"):
            errors.append(f"{record['record_id']} measurement has no unit")
        if "water level" in record["fact"].lower() and record["claim_class"] not in {
            "official_assessment_scope", "official_state_assessment"
        }:
            errors.append(f"{record['record_id']} may be using water level as impact evidence")
        if record["claim_class"] == "official_protective_action" and record["observation_status"] not in {
            "planned_or_announced", "reported_same_day"
        }:
            errors.append(f"{record['record_id']} protective action lacks planned/announced status")

    for event in events:
        for record_id in event["evidence_record_ids"]:
            if record_id not in {item["record_id"] for item in records}:
                errors.append(f"{event['event_id']} references unknown record {record_id}")
        if event["forcing_join"]["causality_claim"]:
            errors.append(f"{event['event_id']} enables an impermissible causality claim")

    candidate_ids = [item["candidate_id"] for item in candidates_doc["candidates"]]
    if len(candidate_ids) != len(set(candidate_ids)):
        errors.append("candidate_id values are not unique")
    for candidate in candidates_doc["candidates"]:
        if candidate["event_id"] not in event_ids:
            errors.append(f"{candidate['candidate_id']} references unknown event")

    if manifest["coverage"]["evidence_records"] != len(records):
        errors.append("manifest evidence record count does not match data")
    if manifest["coverage"]["sources"] != len(sources):
        errors.append("manifest source count does not match source register")
    if manifest["private_archive"]["chunk_limit_bytes"] > 20 * 1024 * 1024:
        errors.append("private archive chunk limit exceeds 20 MiB")
    if manifest["quality_gates"]["impact_inferred_from_water_level"]:
        errors.append("manifest permits impact inference from water level")
    if manifest["quality_gates"]["copyrighted_raw_media_republished"]:
        errors.append("manifest permits copyrighted raw media republication")
    return errors


if __name__ == "__main__":
    failures = validate()
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        raise SystemExit(1)
    print("IMPACT-001 validation passed: records, provenance, event joins, rights gates and archive limits are consistent.")
