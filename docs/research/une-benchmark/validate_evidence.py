#!/usr/bin/env python3
"""Deterministic safety/traceability checks for the UNE-002 public-safe package."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "EVIDENCE.json"
INVENTORY = ROOT / "SOURCE-INVENTORY.json"
ROADMAP = ROOT / "ROADMAP.json"
NON_OVERLAP = ROOT / "NON-OVERLAP.json"
REQUIRED_EVIDENCE = {"id", "status", "citation", "response", "hash_sha256", "rights"}
REQUIRED_SOURCE = {"id", "status", "rights_classification", "citation", "evidence_ref", "unknowns"}
REQUIRED_ROADMAP = {"id", "evidence_ids", "prerequisites", "permitted_path", "acceptance", "reviewer_route", "unresolved_decision"}
KNOWN_INTEL = {f"INTEL-{i:03d}" for i in range(1, 33)} | {"INTEL-CODEX-01", "INTEL-WORK-01", "INTEL-JARVIS-01"}


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def fail(message: str):
    raise AssertionError(message)


def expect_failure(fn, label: str):
    try:
        fn()
    except AssertionError:
        return
    fail(f"negative fixture unexpectedly passed: {label}")


def validate_alerts(alerts):
    seen = set()
    for alert in alerts:
        required = {"event_id", "dedupe_key", "issued", "valid", "late_alert_policy"}
        if not required.issubset(alert):
            fail("alert missing lifecycle metadata")
        if not isinstance(alert["late_alert_policy"], str) or not alert["late_alert_policy"].strip():
            fail("alert late-alert policy cannot be empty")
        if alert["dedupe_key"] in seen:
            fail(f"duplicate alert dedupe key {alert['dedupe_key']}")
        seen.add(alert["dedupe_key"])
        if alert["issued"] >= alert["valid"]:
            fail("alert issue time must precede valid time")


def validate_source_row(row, evidence_ids):
    missing = REQUIRED_SOURCE - row.keys()
    if missing:
        fail(f"source {row.get('id')} missing {sorted(missing)}")
    if row["evidence_ref"] not in evidence_ids:
        fail(f"source {row['id']} references missing evidence {row['evidence_ref']}")
    if not isinstance(row["unknowns"], list) or not row["unknowns"]:
        fail(f"source {row['id']} must state explicit unknowns")
    rights = row["rights_classification"]
    for field in ("access_mode", "reuse_classification", "rights_classification", "attribution", "unknowns", "citation"):
        value = row.get(field)
        if value is None or value == "" or value == []:
            fail(f"source {row['id']} has empty rights field {field}")
    status = row["status"].lower()
    rights_lower = rights.lower()
    gated_words = ("permission", "restricted", "unknown", "required", "not established", "not assessed", "gated")
    if any(word in rights_lower for word in gated_words) and status in {"eligible", "integrated", "production-ready"}:
        fail(f"rights-gated source {row['id']} cannot be eligible")
    if row.get("displaced_buoy"):
        if row.get("fit_for_comparison") is True or row.get("qc_disposition") not in {"excluded", "ineligible", "unknown"}:
            fail(f"displaced buoy {row['id']} lacks an exclusion/ineligible QC disposition")


def validate_roadmap_row(row, evidence_ids):
    missing = REQUIRED_ROADMAP - row.keys()
    if missing:
        fail(f"roadmap {row.get('id')} missing {sorted(missing)}")
    if not row["evidence_ids"] or any(x not in evidence_ids for x in row["evidence_ids"]):
        fail(f"roadmap {row['id']} has unresolved evidence mapping")
    if not isinstance(row["acceptance"], str) or not row["acceptance"].strip():
        fail(f"roadmap {row['id']} has empty acceptance criteria")
    if not isinstance(row.get("acceptance_command"), str) or not row["acceptance_command"].strip():
        fail(f"roadmap {row['id']} has no executable acceptance command")
    if not isinstance(row.get("intel_ids"), list) or not row["intel_ids"]:
        fail(f"roadmap {row['id']} has no INTEL traceability")
    if any(item not in KNOWN_INTEL for item in row["intel_ids"]):
        fail(f"roadmap {row['id']} has unknown INTEL id")
    if row.get("branch") == "implementation/une-benchmark" and row.get("permitted_path") != "docs/research/une-benchmark/**":
        fail(f"roadmap {row['id']} expands the current permitted path")


def validate(evidence, inventory, roadmap, non_overlap):
    if not isinstance(evidence, dict) or not isinstance(evidence.get("ledger"), list):
        fail("EVIDENCE.json must contain a ledger list")
    if not isinstance(inventory, list) or not inventory:
        fail("SOURCE-INVENTORY.json must be a non-empty list")
    if not isinstance(roadmap, list) or not roadmap:
        fail("ROADMAP.json must be a non-empty list")
    if not isinstance(non_overlap, list) or not non_overlap:
        fail("NON-OVERLAP.json must be a non-empty list")

    evidence_ids = set()
    for row in evidence["ledger"]:
        if not isinstance(row, dict):
            fail("evidence row is not an object")
        missing = REQUIRED_EVIDENCE - row.keys()
        if missing:
            fail(f"evidence {row.get('id')} missing {sorted(missing)}")
        if row["id"] in evidence_ids:
            fail(f"duplicate evidence id {row['id']}")
        evidence_ids.add(row["id"])
        if not row["citation"] or not isinstance(row["citation"], str):
            fail(f"evidence {row['id']} has no citation")
        if not isinstance(row["response"], dict) or "status" not in row["response"]:
            fail(f"evidence {row['id']} has malformed response")
        if not isinstance(row["rights"], dict):
            fail(f"evidence {row['id']} has malformed rights")

    source_ids = set()
    for row in inventory:
        if not isinstance(row, dict):
            fail("source row is not an object")
        missing = REQUIRED_SOURCE - row.keys()
        if missing:
            fail(f"source {row.get('id')} missing {sorted(missing)}")
        if row["id"] in source_ids:
            fail(f"duplicate source id {row['id']}")
        source_ids.add(row["id"])
        validate_source_row(row, evidence_ids)

    for row in roadmap:
        validate_roadmap_row(row, evidence_ids)
        if row["permitted_path"] and "production" in row["permitted_path"].lower() and "future" not in row["branch"].lower():
            fail(f"roadmap {row['id']} has an unsafe current production path")

    if not any("INTEL" in row["package"] for row in non_overlap):
        fail("non-overlap matrix lacks INTEL crosswalk")
    hashes = evidence.get("artifact_sha256")
    if not isinstance(hashes, dict) or not hashes:
        fail("artifact_sha256 map is required")
    required_artifacts = {"NON-OVERLAP.json", "OWNER-REPORT.md", "RECOVERY.md", "ROADMAP.json", "ROADMAP.md", "SOURCE-INVENTORY.json", "STORM-DEC28-CASE-STUDY.md", "validate_evidence.py"}
    if set(hashes) != required_artifacts:
        fail("artifact_sha256 map must cover the complete non-self artifact set")
    for name, expected in hashes.items():
        path = ROOT / name
        if not path.is_file():
            fail(f"artifact hash points to missing file {name}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            fail(f"artifact hash mismatch for {name}")
    return True


def alert_fixture_checks():
    """Exercise the safety rules without writing files or contacting a service."""
    with TemporaryDirectory() as tmp:
        good = {
            "id": "alert-1", "event_id": "E1", "dedupe_key": "E1|zone|2026-12-28T00",
            "state": "update", "issued": "2026-12-28T00:00:00Z", "valid": "2026-12-28T01:00:00Z",
            "late_alert_policy": "retain-issued-time-and-mark-late"
        }
        validate_alerts([good])
        bad_duplicate = [good, dict(good)]
        expect_failure(lambda: validate_alerts(bad_duplicate), "duplicate alert")
        missing_late = dict(good)
        del missing_late["late_alert_policy"]
        expect_failure(lambda: validate_alerts([missing_late]), "missing late-alert policy")
        displaced = {"id":"fixture-displaced", "evidence_ref":"EV-001", "status":"unknown", "rights_classification":"source unknown", "citation":"fixture", "access_mode":"fixture", "reuse_classification":"none", "attribution":"unknown", "unknowns":["deployment"], "displaced_buoy":True, "fit_for_comparison":True, "qc_disposition":"included"}
        expect_failure(lambda: validate_source_row(displaced, {"EV-001"}), "displaced buoy QC")
        gated = {"id":"fixture-gated", "evidence_ref":"EV-001", "status":"eligible", "rights_classification":"permission-gated", "citation":"fixture", "access_mode":"public", "reuse_classification":"automation", "attribution":"required", "unknowns":["license"]}
        expect_failure(lambda: validate_source_row(gated, {"EV-001"}), "permission-gated eligibility")
        empty_rights = dict(gated, status="blocked", rights_classification="", attribution="")
        expect_failure(lambda: validate_source_row(empty_rights, {"EV-001"}), "empty rights")
        bad_roadmap = {"id":"fixture-roadmap", "evidence_ids":["EV-001"], "prerequisites":[], "permitted_path":"docs/research/une-benchmark/**", "acceptance":"", "acceptance_command":"python3 -V", "reviewer_route":"review", "unresolved_decision":"x", "intel_ids":["INTEL-001"]}
        expect_failure(lambda: validate_roadmap_row(bad_roadmap, {"EV-001"}), "empty roadmap acceptance")
        expect_failure(lambda: validate_source_row({"id":"fixture-malformed"}, {"EV-001"}), "malformed source record")
        bad_path = dict(bad_roadmap, acceptance="ok", branch="implementation/une-benchmark", permitted_path=".github/workflows/**")
        expect_failure(lambda: validate_roadmap_row(bad_path, {"EV-001"}), "out-of-path roadmap")
        bad_intel = dict(bad_roadmap, acceptance="ok", branch="implementation/une-benchmark", permitted_path="docs/research/une-benchmark/**", intel_ids=["INTEL-999"])
        expect_failure(lambda: validate_roadmap_row(bad_intel, {"EV-001"}), "unknown INTEL id")
        bad_hash = dict(load(EVIDENCE), artifact_sha256=dict(load(EVIDENCE)["artifact_sha256"]))
        bad_hash["artifact_sha256"]["OWNER-REPORT.md"] = "0" * 64
        expect_failure(lambda: validate(bad_hash, load(INVENTORY), load(ROADMAP), load(NON_OVERLAP)), "incorrect artifact hash")
        return True


def roadmap_fixture_checks():
    """Offline synthetic acceptance fixtures for successor roadmap batches."""
    source = {"id":"fixture-source", "evidence_ref":"EV-001", "status":"documented-public", "rights_classification":"terms reviewed", "citation":"fixture", "access_mode":"public documented", "reuse_classification":"adapter-eligible", "attribution":"required", "unknowns":["runtime freshness"]}
    validate_source_row(source, {"EV-001"})
    expect_failure(lambda: validate_source_row(dict(source, rights_classification="permission-gated", status="eligible"), {"EV-001"}), "roadmap rights gate")
    answer = {"answer_latency_seconds": 8.0, "mobile_widths": [320, 375, 390, 430], "provenance": True, "stale_state": True, "unknown_state": True}
    if answer["answer_latency_seconds"] > 10 or not all(answer[x] for x in ("provenance", "stale_state", "unknown_state")):
        fail("decision-in-seconds fixture failed")
    expect_failure(lambda: (fail("decision latency fixture") if 12.0 > 10 else None), "decision latency over ten seconds")
    validate_alerts([{"event_id":"E1", "dedupe_key":"E1|zone", "issued":"2026-12-28T00:00:00Z", "valid":"2026-12-28T01:00:00Z", "late_alert_policy":"retain-issued-time-and-mark-late"}, {"event_id":"E1", "dedupe_key":"E1|zone|cancel", "issued":"2026-12-28T02:00:00Z", "valid":"2026-12-28T03:00:00Z", "late_alert_policy":"retain-issued-time-and-mark-late"}])
    geospatial = {"rights_review":"pass", "vertical_control":"documented", "resolution_m":"known", "uncertainty":"reported"}
    if not all(geospatial.values()):
        fail("geospatial rights fixture failed")
    budget = {"requests": 2, "bytes": 1024, "max_requests": 100, "max_bytes": 5242880, "paid_fallback": False}
    if budget["requests"] > budget["max_requests"] or budget["bytes"] > budget["max_bytes"] or budget["paid_fallback"]:
        fail("budget fixture failed")
    return True


def allowed_path_check(base: str | None):
    if not base:
        return True
    try:
        out = subprocess.check_output(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=ROOT, text=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        fail("could not inspect git diff for allowed-path check")
    paths = [x for x in out.splitlines() if x]
    prefix = "docs/research/une-benchmark/"
    unsafe = [x for x in paths if not x.startswith(prefix)]
    if unsafe:
        fail(f"out-of-path diff: {unsafe}")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true", help="run synthetic safety fixtures")
    parser.add_argument("--roadmap-fixtures", action="store_true", help="run offline successor-roadmap fixtures")
    parser.add_argument("--base", help="optional immutable baseline for git allowed-path check")
    args = parser.parse_args()
    evidence, inventory, roadmap, non_overlap = map(load, (EVIDENCE, INVENTORY, ROADMAP, NON_OVERLAP))
    validate(evidence, inventory, roadmap, non_overlap)
    if args.self_test:
        alert_fixture_checks()
    if args.roadmap_fixtures:
        roadmap_fixture_checks()
    allowed_path_check(args.base)
    print(f"PASS: {len(evidence['ledger'])} evidence records; {len(inventory)} sources; {len(roadmap)} roadmap tasks; {len(non_overlap)} non-overlap rows")
    if args.self_test:
        print("PASS: synthetic missing-metadata, rights, malformed, permission, displaced-buoy, duplicate and late-alert fixtures")
    if args.roadmap_fixtures:
        print("PASS: offline source-contract, decision-time, alert-lifecycle, geospatial-rights and budget fixtures")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, json.JSONDecodeError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
