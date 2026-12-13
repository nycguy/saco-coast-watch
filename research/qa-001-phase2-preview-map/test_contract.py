#!/usr/bin/env python3
"""Verify the machine-readable Phase 2 consumer contract and evidence matrix."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


SOURCE_SHA = "cf21942f60d77042335eb0349344a00fa69c8bff"
CANDIDATE_ID = "sacocast-campaign8-cf21942f60d7"
PRODUCER = "qa-001-notify-004-phase2-work"


def contract(matrix: dict, source: dict) -> dict:
    blocked = any(item.get("outcome") == "BLOCKED" for item in matrix.get("cases", []))
    return {
        "schema_version": 1,
        "contract_id": "qa001-notify004-phase2-preview-map-consumer-v1",
        "producer": PRODUCER,
        "status": "blocked_by_required_browser_runtime" if blocked else "research_evidence_only",
        "inputs": {
            "source_sha": SOURCE_SHA,
            "candidate_id": CANDIDATE_ID,
            "publication_manifest_sha256": source["candidate"]["publication_manifest_sha256"],
            "fixture_manifest_sha256": source["fixture_manifest"]["sha256"],
            "rights": "synthetic_tiles_only; public repository candidate inputs remain research-only",
        },
        "accept_only_when": [
            "case source_sha equals the immutable candidate source SHA",
            "case candidate_id and built publication manifest hash equal the recorded inputs",
            "route is loopback local evidence and all non-loopback requests were intercepted or denied",
            "required candidate assets have status 200 and hashes equal source-manifest values",
            "production_eligible is false and hosted_https_verified, physical_device_verified, notify004_accepted are false",
        ],
        "reject_when": [
            "marker, manifest, root, asset status, asset bytes or asset hash differs from the expected candidate",
            "a route redirects to another root or returns non-HTML/error content",
            "a test uses a live tile/provider route, hosted preview, physical device, real subscription or notification",
            "synthetic map pixels are interpreted as geography, imagery, hazard, bathymetry or operational evidence",
            "recovery_retry remains classified as a failure because the fallback stays visible after tile recovery",
        ],
        "consumer_actions": {
            "positive_candidate_route": "eligible for local reproduction of candidate identity only",
            "negative_route_cases": "retain as gate evidence against server confusion, stale marker, missing asset, redirect and error acceptance",
            "map_all_success": "retain as synthetic rendering control; not a real basemap acceptance",
            "map_partial_mixed_corrupt_all_fail": "retain fallback visibility, local-layer and camera-link behavior",
            "map_bounded_delay": "retain bounded-response timing evidence; do not infer production timeout behavior",
            "map_recovery_retry": "open defect for follow-up; do not classify fallback recovery as passed",
        },
        "non_claims": [
            "No hosted HTTPS verification",
            "No physical Safari, iPhone, Home Screen or VoiceOver verification",
            "No notification permission, subscription, delivery or NOTIFY-004 acceptance",
            "No production deployment, Worker/D1 change or real tile availability claim",
            "No scientific, geographic or hazard inference from synthetic pixels",
        ],
        "observed_case_count": len(matrix.get("cases", [])),
        "observed_outcomes": {
            "pass": sum(item.get("outcome") == "PASS" for item in matrix.get("cases", [])),
            "fail": sum(item.get("outcome") == "FAIL" for item in matrix.get("cases", [])),
        },
    }


def verify(matrix: dict, source: dict) -> list[str]:
    failures: list[str] = []
    if matrix.get("schema_version") != 1:
        failures.append("matrix schema_version is not 1")
    if source.get("candidate", {}).get("source_sha") != SOURCE_SHA:
        failures.append("source manifest candidate source SHA mismatch")
    if source.get("candidate", {}).get("candidate_id") != CANDIDATE_ID:
        failures.append("source manifest candidate ID mismatch")
    cases = matrix.get("cases", [])
    required = {"case_id", "source_sha", "candidate_id", "route_kind", "viewport", "expected", "observed", "metrics", "outcome", "artifact_hashes", "production_eligible", "hosted_https_verified", "physical_device_verified", "notify004_accepted", "no_live_delivery"}
    for case in cases:
        missing = sorted(required - set(case))
        if missing:
            failures.append(f"{case.get('case_id')}: missing {missing}")
        if case.get("source_sha") != SOURCE_SHA:
            failures.append(f"{case.get('case_id')}: source SHA mismatch")
        if case.get("candidate_id") != CANDIDATE_ID:
            failures.append(f"{case.get('case_id')}: candidate ID mismatch")
        if case.get("production_eligible") is not False or case.get("hosted_https_verified") is not False or case.get("physical_device_verified") is not False or case.get("notify004_accepted") is not False:
            failures.append(f"{case.get('case_id')}: unsafe acceptance flag")
        if case.get("no_live_delivery") is not True:
            failures.append(f"{case.get('case_id')}: live delivery boundary not proven")
        if not isinstance(case.get("viewport", {}).get("width"), int):
            failures.append(f"{case.get('case_id')}: viewport width missing")
    if cases and all(case.get("outcome") == "BLOCKED" for case in cases):
        for case in cases:
            if "managed Playwright Chromium unavailable" not in (case.get("failure_reason") or ""):
                failures.append(f"{case.get('case_id')}: blocked case lacks the exact browser blocker")
        return failures
    route = {item["case_id"]: item for item in cases if item.get("case_id", "").startswith("route-")}
    if route.get("route-positive_candidate", {}).get("outcome") != "PASS":
        failures.append("positive candidate route did not pass")
    for name in ("wrong_legacy_root", "stale_candidate_marker", "mismatched_manifest_assets", "missing_required_asset", "redirect_wrong_origin", "error_non_html"):
        if route.get(f"route-{name}", {}).get("outcome") != "PASS":
            failures.append(f"negative route {name} did not pass its rejection assertion")
    map_cases = [item for item in cases if item.get("case_id", "").startswith("map-")]
    widths = {item.get("viewport", {}).get("width") for item in map_cases}
    if not {390, 1440}.issubset(widths):
        failures.append("map matrix does not include both 390 and 1440 CSS px")
    recovery = [item for item in map_cases if "recovery_retry" in item.get("case_id", "")]
    if not recovery:
        failures.append("recovery_retry case missing")
    elif not any(item.get("outcome") == "FAIL" and "fallback remains visible" in (item.get("failure_reason") or "") for item in recovery):
        failures.append("recovery defect was not preserved as an explicit failure")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path)
    parser.add_argument("--source-manifest", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--unit", action="store_true", help="run positive and negative verifier unit checks")
    args = parser.parse_args()
    if args.unit:
        source = {"candidate": {"source_sha": SOURCE_SHA, "candidate_id": CANDIDATE_ID, "publication_manifest_sha256": "manifest"}, "fixture_manifest": {"sha256": "fixture"}}
        base = {"case_id": "route-positive_candidate", "source_sha": SOURCE_SHA, "candidate_id": CANDIDATE_ID, "route_kind": "unit", "viewport": {"width": 1440}, "expected": {}, "observed": {}, "metrics": {}, "outcome": "PASS", "artifact_hashes": {}, "production_eligible": False, "hosted_https_verified": False, "physical_device_verified": False, "notify004_accepted": False, "no_live_delivery": True}
        names = ["wrong_legacy_root", "stale_candidate_marker", "mismatched_manifest_assets", "missing_required_asset", "redirect_wrong_origin", "error_non_html"]
        negative = [dict(base, case_id=f"route-{name}", outcome="PASS") for name in names]
        matrix = {"schema_version": 1, "cases": [base, *negative, dict(base, case_id="map-recovery_retry-390", viewport={"width": 390}, outcome="FAIL", failure_reason="reproducible recovery defect: tiles reload, but the accessible fallback remains visible after recovery") , dict(base, case_id="map-all_success-390", viewport={"width": 390}, outcome="PASS"), dict(base, case_id="map-all_success-1440", viewport={"width": 1440}, outcome="PASS")]}
        failures = verify(matrix, source)
        if failures:
            print(json.dumps({"status": "failed", "failures": failures}, sort_keys=True))
            return 1
        print(json.dumps({"status": "passed", "positive": "accepted", "negative": "accepted as rejection evidence"}, sort_keys=True))
        return 0
    if not args.matrix or not args.source_manifest or not args.output:
        parser.error("--matrix, --source-manifest and --output are required unless --unit is used")
    matrix = json.loads(args.matrix.read_text(encoding="utf-8"))
    source = json.loads(args.source_manifest.read_text(encoding="utf-8"))
    failures = verify(matrix, source)
    result = contract(matrix, source)
    result["validation"] = {"status": "passed" if not failures else "failed", "failures": failures}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["validation"]["status"], "failures": failures, "output": str(args.output)}, sort_keys=True))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
