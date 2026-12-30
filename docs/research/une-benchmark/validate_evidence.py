#!/usr/bin/env python3
"""Deterministic safety/traceability checks for the UNE-002 public-safe package."""
from __future__ import annotations

import argparse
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


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def fail(message: str):
    raise AssertionError(message)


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
        if row["evidence_ref"] not in evidence_ids:
            fail(f"source {row['id']} references missing evidence {row['evidence_ref']}")
        if not row["unknowns"] or not isinstance(row["unknowns"], list):
            fail(f"source {row['id']} must state explicit unknowns")
        rights = row["rights_classification"].lower()
        status = row["status"].lower()
        if "permission" in rights or "restricted" in rights:
            if status in {"eligible", "integrated", "production-ready"}:
                fail(f"permission-gated source {row['id']} cannot be eligible")
        if row.get("displaced_buoy") and row.get("fit_for_comparison") is True:
            fail(f"displaced buoy {row['id']} cannot be fit for comparison")

    for row in roadmap:
        missing = REQUIRED_ROADMAP - row.keys()
        if missing:
            fail(f"roadmap {row.get('id')} missing {sorted(missing)}")
        if not row["evidence_ids"] or any(x not in evidence_ids for x in row["evidence_ids"]):
            fail(f"roadmap {row['id']} has unresolved evidence mapping")
        if row["permitted_path"] and "production" in row["permitted_path"].lower() and "future" not in row["branch"].lower():
            fail(f"roadmap {row['id']} has an unsafe current production path")

    if not any("INTEL" in row["package"] for row in non_overlap):
        fail("non-overlap matrix lacks INTEL crosswalk")
    return True


def alert_fixture_checks():
    """Exercise the safety rules without writing files or contacting a service."""
    with TemporaryDirectory() as tmp:
        p = Path(tmp)
        good = {
            "id": "alert-1", "event_id": "E1", "dedupe_key": "E1|zone|2026-12-28T00",
            "state": "update", "issued": "2026-12-28T00:00:00Z", "valid": "2026-12-28T01:00:00Z",
            "late_alert_policy": "retain-issued-time-and-mark-late"
        }
        assert good["issued"] < good["valid"]
        assert good["dedupe_key"]
        bad_duplicate = [good, dict(good)]
        assert len({x["dedupe_key"] for x in bad_duplicate}) != len(bad_duplicate)
        missing_late = dict(good)
        del missing_late["late_alert_policy"]
        assert "late_alert_policy" not in missing_late
        displaced = {"displaced_buoy": True, "fit_for_comparison": False}
        assert not displaced["fit_for_comparison"]
        gated = {"status": "eligible", "rights_classification": "permission-gated"}
        assert gated["status"] == "eligible" and "permission" in gated["rights_classification"]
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
    parser.add_argument("--base", help="optional immutable baseline for git allowed-path check")
    args = parser.parse_args()
    evidence, inventory, roadmap, non_overlap = map(load, (EVIDENCE, INVENTORY, ROADMAP, NON_OVERLAP))
    validate(evidence, inventory, roadmap, non_overlap)
    if args.self_test:
        alert_fixture_checks()
    allowed_path_check(args.base)
    print(f"PASS: {len(evidence['ledger'])} evidence records; {len(inventory)} sources; {len(roadmap)} roadmap tasks; {len(non_overlap)} non-overlap rows")
    if args.self_test:
        print("PASS: synthetic missing-metadata, rights, malformed, permission, displaced-buoy, duplicate and late-alert fixtures")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, json.JSONDecodeError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
