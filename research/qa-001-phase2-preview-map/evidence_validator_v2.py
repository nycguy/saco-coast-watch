#!/usr/bin/env python3
"""Fail-closed, browser-independent validator for the Phase 2 evidence bundle.

This is intentionally versioned separately from the producer's original
``test_contract.py`` and never rewrites the original matrix or source ledger.
It distinguishes a complete blocked ledger from measured evidence and rejects
partial, fabricated, contradictory, duplicate, extra, or hash-inconsistent
records.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any


SOURCE_SHA = "cf21942f60d77042335eb0349344a00fa69c8bff"
CANDIDATE_ID = "sacocast-campaign8-cf21942f60d7"
BASELINE_SHA = "55cea319baabef6c8a2200580733fa7185901036"
VALIDATOR_ID = "qa001-notify004-phase2-evidence-validator-v2"
VALIDATOR_VERSION = "2.0.0"
HEX64 = re.compile(r"^[0-9a-f]{64}$")

CASE_SPECS: dict[str, dict[str, Any]] = {
    "route-positive_candidate": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-wrong_legacy_root": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-stale_candidate_marker": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-mismatched_manifest_assets": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-missing_required_asset": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-redirect_wrong_origin": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
    "route-error_non_html": {"kind": "route", "viewport": {"width": 1440, "height": 1000}},
}
for _scenario in ("all_success", "partial_mixed", "corrupt_response", "bounded_delay", "all_fail", "recovery_retry"):
    for _width in (390, 1440):
        CASE_SPECS[f"map-{_scenario}-{_width}"] = {
            "kind": "map",
            "viewport": {"width": _width, "height": 900},
            "scenario": _scenario,
        }

REQUIRED_CANDIDATE_ASSETS = {
    "research.html",
    "research.css",
    "research.mjs",
    "data/review-candidate.json",
    "data/publication-manifest.json",
    "manifest.webmanifest",
    "push-sw.js",
}
REQUIRED_FLAGS = ("production_eligible", "hosted_https_verified", "physical_device_verified", "notify004_accepted", "no_live_delivery")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def safe_relative(raw: Any) -> bool:
    if not isinstance(raw, str) or not raw or "\\" in raw:
        return False
    path = PurePosixPath(raw)
    return not path.is_absolute() and ".." not in path.parts and str(path) == raw


def under(root: Path, relative: str) -> Path | None:
    if not safe_relative(relative):
        return None
    root = root.resolve()
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    return candidate


def tree_manifest(root: Path) -> tuple[str, int]:
    entries = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            entries.append({"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return sha256_bytes(encoded), len(entries)


def check_hash_entry(findings: list[str], label: str, path: Path | None, expected: dict[str, Any]) -> None:
    if path is None:
        findings.append(f"{label}: unsafe or out-of-root relative path")
        return
    if not path.is_file():
        findings.append(f"{label}: file is missing")
        return
    actual_bytes = path.stat().st_size
    actual_hash = sha256_file(path)
    if expected.get("bytes") != actual_bytes:
        findings.append(f"{label}: byte length mismatch")
    if expected.get("sha256") != actual_hash:
        findings.append(f"{label}: SHA-256 mismatch")


def validate_source_manifest(source: dict[str, Any], candidate_root: Path, legacy_root: Path, fixture_root: Path) -> tuple[list[str], dict[str, Any]]:
    findings: list[str] = []
    candidate = source.get("candidate", {})
    if candidate.get("source_sha") != SOURCE_SHA:
        findings.append("source manifest candidate source SHA mismatch")
    if candidate.get("candidate_id") != CANDIDATE_ID:
        findings.append("source manifest candidate ID mismatch")
    if not candidate_root.is_dir():
        findings.append("candidate artifact root is missing")
    if not legacy_root.is_dir():
        findings.append("legacy artifact root is missing")
    publication = candidate_root / "data/publication-manifest.json"
    if not publication.is_file():
        findings.append("candidate publication manifest is missing")
    elif sha256_file(publication) != candidate.get("publication_manifest_sha256"):
        findings.append("candidate publication manifest SHA-256 mismatch")

    assets = source.get("assets", {})
    for relative, expected in assets.items():
        root = candidate_root if relative in REQUIRED_CANDIDATE_ASSETS else legacy_root
        check_hash_entry(findings, f"source asset {relative}", under(root, relative), expected)

    legacy = source.get("legacy", {})
    if legacy_root.is_dir():
        actual_tree, actual_count = tree_manifest(legacy_root)
        if actual_tree != legacy.get("artifact_sha256"):
            findings.append("legacy artifact tree SHA-256 mismatch")
        if actual_count != legacy.get("file_count"):
            findings.append("legacy artifact file count mismatch")

    fixture_info = source.get("fixture_manifest", {})
    fixture_path = fixture_root / "fixture-manifest.json"
    if not fixture_path.is_file():
        findings.append("synthetic fixture manifest is missing")
    elif sha256_file(fixture_path) != fixture_info.get("sha256"):
        findings.append("synthetic fixture manifest SHA-256 mismatch")
    else:
        try:
            fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
            for relative, expected in fixture.get("files", {}).items():
                check_hash_entry(findings, f"fixture {relative}", under(fixture_root, relative), expected)
        except (OSError, json.JSONDecodeError) as error:
            findings.append(f"synthetic fixture manifest unreadable: {type(error).__name__}")

    return findings, {
        "candidate_source_sha": candidate.get("source_sha"),
        "candidate_id": candidate.get("candidate_id"),
        "publication_manifest_sha256": candidate.get("publication_manifest_sha256"),
        "fixture_manifest_sha256": fixture_info.get("sha256"),
        "asset_count": len(assets),
    }


def validate_artifact_hashes(findings: list[str], case_id: str, artifact_hashes: Any, evidence_root: Path, source: dict[str, Any], candidate_root: Path, legacy_root: Path) -> None:
    if not isinstance(artifact_hashes, dict) or not artifact_hashes:
        findings.append(f"{case_id}: measured evidence has no durable artifact hashes")
        return
    source_assets = source.get("assets", {})
    for relative, expected_hash in artifact_hashes.items():
        if not safe_relative(relative) or not isinstance(expected_hash, str) or not HEX64.fullmatch(expected_hash):
            findings.append(f"{case_id}: invalid artifact hash path or digest")
            continue
        if relative in source_assets:
            root = candidate_root if relative in REQUIRED_CANDIDATE_ASSETS else legacy_root
            path = under(root, relative)
        else:
            path = under(evidence_root, relative)
        if path is None or not path.is_file():
            findings.append(f"{case_id}: artifact path missing or outside allowed roots: {relative}")
        elif sha256_file(path) != expected_hash:
            findings.append(f"{case_id}: artifact hash mismatch: {relative}")


def validate_case(findings: list[str], case: dict[str, Any], spec: dict[str, Any], source: dict[str, Any], evidence_root: Path, candidate_root: Path, legacy_root: Path) -> None:
    case_id = case.get("case_id", "<missing-case-id>")
    expected_pub = source.get("candidate", {}).get("publication_manifest_sha256")
    expected_fixture = source.get("fixture_manifest", {}).get("sha256")
    if case.get("source_sha") != SOURCE_SHA:
        findings.append(f"{case_id}: source SHA mismatch")
    if case.get("candidate_id") != CANDIDATE_ID:
        findings.append(f"{case_id}: candidate ID mismatch")
    if case.get("built_publication_sha256") != expected_pub:
        findings.append(f"{case_id}: publication manifest pin mismatch")
    if case.get("fixture_sha256") != expected_fixture:
        findings.append(f"{case_id}: fixture manifest pin mismatch")
    if case.get("viewport") != spec["viewport"]:
        findings.append(f"{case_id}: viewport mismatch")
    if case.get("route_kind") not in {"local-route-identity", "legacy-local-synthetic-tile-interception"}:
        findings.append(f"{case_id}: unexpected route kind")
    for flag in REQUIRED_FLAGS:
        if case.get(flag) is not (True if flag == "no_live_delivery" else False):
            findings.append(f"{case_id}: unsafe or missing flag {flag}")

    outcome = case.get("outcome")
    if outcome not in {"PASS", "FAIL", "UNKNOWN", "BLOCKED"}:
        findings.append(f"{case_id}: invalid outcome")
        return
    observed = case.get("observed")
    if not isinstance(observed, dict):
        findings.append(f"{case_id}: observed data is not an object")
        return
    if outcome == "BLOCKED":
        if observed.get("status") != "not_executed" or "managed Playwright Chromium unavailable" not in str(case.get("failure_reason", "")):
            findings.append(f"{case_id}: blocked case lacks a concrete launch interruption diagnostic")
        return
    if outcome == "UNKNOWN":
        if not case.get("failure_reason") or observed.get("status") not in {"case_error", "unmeasured_recovery"}:
            findings.append(f"{case_id}: unknown case lacks a distinct interruption or unmeasured-recovery diagnostic")
        return

    if not isinstance(case.get("metrics"), dict) or not case.get("metrics"):
        findings.append(f"{case_id}: measured case has no concrete metrics")
    if observed.get("status") == "not_executed":
        findings.append(f"{case_id}: measured outcome is marked not executed")
    validate_artifact_hashes(findings, case_id, case.get("artifact_hashes"), evidence_root, source, candidate_root, legacy_root)
    if spec["kind"] == "route":
        if not isinstance(observed.get("response_status"), int):
            findings.append(f"{case_id}: route response status is not measured")
        if not isinstance(observed.get("final_url"), str):
            findings.append(f"{case_id}: final route URL is not measured")
        if not isinstance(observed.get("external_requests_intercepted"), list):
            findings.append(f"{case_id}: external-request boundary is not measured")
        if observed.get("permission_calls") != 0:
            findings.append(f"{case_id}: permission mock was invoked")
        if observed.get("service_workers") != "blocked":
            findings.append(f"{case_id}: service-worker policy is not fail-closed")
        if observed.get("secure_context") is not False:
            findings.append(f"{case_id}: secure-context observation is absent or claims HTTPS")
        if case_id == "route-positive_candidate":
            marker = observed.get("marker", {})
            if observed.get("response_status") != 200 or not str(observed.get("final_url", "")).endswith("/research.html"):
                findings.append(f"{case_id}: positive route did not reach the exact candidate research route")
            if marker.get("candidate_id") != CANDIDATE_ID or marker.get("source_commit") != SOURCE_SHA:
                findings.append(f"{case_id}: positive route marker is not authenticated by content")
            if observed.get("manifest_source_commit") != SOURCE_SHA:
                findings.append(f"{case_id}: positive route manifest pin is not authenticated by content")
            fetched = observed.get("fetched", {})
            if not isinstance(fetched, dict) or any(item.get("status") != 200 for item in fetched.values() if isinstance(item, dict)):
                findings.append(f"{case_id}: positive route has missing or failed required assets")
        else:
            if case.get("outcome") == "PASS" and not (
                observed.get("response_status", 0) >= 400
                or observed.get("final_url") != observed.get("expected_url")
                or observed.get("marker", {}).get("candidate_id") != CANDIDATE_ID
                or observed.get("manifest_source_commit") != SOURCE_SHA
                or any(item.get("status") != 200 for item in observed.get("fetched", {}).values() if isinstance(item, dict))
            ):
                findings.append(f"{case_id}: negative route PASS lacks a concrete rejection observation")
    else:
        tile_counts = observed.get("tile_counts")
        if not isinstance(tile_counts, dict) or any(not isinstance(tile_counts.get(key), int) for key in ("requested", "loaded", "error", "pending")):
            findings.append(f"{case_id}: tile counts are not concrete measurements")
        if not isinstance(observed.get("initial"), dict):
            findings.append(f"{case_id}: initial map observation is missing")
        if not isinstance(observed.get("external_requests_intercepted"), list):
            findings.append(f"{case_id}: external tile boundary is not measured")
        if observed.get("permission_calls") != 0 or observed.get("service_workers") != "blocked" or observed.get("secure_context") is not False:
            findings.append(f"{case_id}: map browser safeguards are not fail-closed")
        if spec.get("scenario") == "recovery_retry":
            recovery = observed.get("recovery", {})
            if recovery.get("status") != "measured" or not isinstance(recovery.get("after_retry"), dict):
                findings.append(f"{case_id}: recovery outcome is unmeasured or hypothetical")


def validate_bundle(matrix: dict[str, Any], source: dict[str, Any], evidence_root: Path, candidate_root: Path, legacy_root: Path, fixture_root: Path) -> dict[str, Any]:
    findings, pins = validate_source_manifest(source, candidate_root, legacy_root, fixture_root)
    cases = matrix.get("cases") if isinstance(matrix, dict) else None
    if not isinstance(cases, list):
        findings.append("matrix cases is not a list")
        cases = []
    ids = [case.get("case_id") if isinstance(case, dict) else None for case in cases]
    expected_ids = set(CASE_SPECS)
    actual_ids = {case_id for case_id in ids if case_id is not None}
    duplicates = sorted({case_id for case_id in ids if case_id is not None and ids.count(case_id) > 1})
    if len(cases) != len(CASE_SPECS):
        findings.append(f"matrix must contain exactly {len(CASE_SPECS)} cases, found {len(cases)}")
    if duplicates:
        findings.append(f"duplicate case identities: {duplicates}")
    if actual_ids - expected_ids:
        findings.append(f"unexpected case identities: {sorted(actual_ids - expected_ids)}")
    if expected_ids - actual_ids:
        findings.append(f"missing case identities: {sorted(expected_ids - actual_ids)}")
    for case in cases:
        if not isinstance(case, dict):
            findings.append("case entry is not an object")
            continue
        case_id = case.get("case_id")
        if case_id in CASE_SPECS:
            validate_case(findings, case, CASE_SPECS[case_id], source, evidence_root, candidate_root, legacy_root)

    outcomes = [case.get("outcome") for case in cases if isinstance(case, dict)]
    outcome_set = set(outcomes)
    if "BLOCKED" in outcome_set and outcome_set != {"BLOCKED"}:
        findings.append("blocked and measured/unknown outcomes are mixed; partial evidence is not a complete ledger")
    if any(outcome not in {"PASS", "FAIL", "UNKNOWN", "BLOCKED"} for outcome in outcomes):
        findings.append("matrix contains an invalid outcome")

    if findings:
        classification = "invalid"
        consumable = False
    elif outcome_set == {"BLOCKED"} and len(cases) == len(CASE_SPECS):
        classification = "all_blocked_ledger_non_consumable"
        consumable = False
    elif "UNKNOWN" in outcome_set:
        classification = "measured_with_unknown_non_consumable"
        consumable = False
    else:
        classification = "complete_measured_evidence"
        consumable = True
    return {
        "schema_version": 2,
        "validator_id": VALIDATOR_ID,
        "validator_version": VALIDATOR_VERSION,
        "classification": classification,
        "evidence_consumable": consumable,
        "original_record_preserved": True,
        "pins": pins,
        "case_count": len(cases),
        "expected_case_count": len(CASE_SPECS),
        "outcome_counts": {outcome: outcomes.count(outcome) for outcome in ("PASS", "FAIL", "UNKNOWN", "BLOCKED")},
        "findings": findings,
        "safeguards": {
            "exact_registered_case_set": not any("case identities" in finding or "exactly 19" in finding for finding in findings),
            "content_authenticated_assets": not any("mismatch" in finding or "missing" in finding for finding in findings),
            "blocked_ledger_non_consumable": True,
            "browser_launch_not_invoked": True,
            "no_permission_or_delivery": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--source-manifest", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--legacy-root", type=Path, required=True)
    parser.add_argument("--fixture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    matrix_bytes = args.matrix.read_bytes()
    source_bytes = args.source_manifest.read_bytes()
    contract_path = args.evidence_root / "results/consumer-contract.json"
    result = validate_bundle(
        json.loads(matrix_bytes),
        json.loads(source_bytes),
        args.evidence_root.resolve(),
        args.candidate_root.resolve(),
        args.legacy_root.resolve(),
        args.fixture_root.resolve(),
    )
    result["inputs"] = {
        "matrix_path": "results/matrix.json",
        "matrix_sha256": sha256_bytes(matrix_bytes),
        "source_manifest_path": "results/source-manifest.json",
        "source_manifest_sha256": sha256_bytes(source_bytes),
        "original_contract_sha256": sha256_file(contract_path) if contract_path.is_file() else None,
        "candidate_root": "runtime-supplied candidate artifact root; not persisted as an absolute path",
        "legacy_root": "runtime-supplied legacy artifact root; not persisted as an absolute path",
        "fixture_root": "runtime-supplied synthetic fixture root; not persisted as an absolute path",
    }
    result["command"] = "python3 evidence_validator_v2.py --matrix results/matrix.json --source-manifest results/source-manifest.json --evidence-root . --candidate-root <candidate> --legacy-root <legacy> --fixture-root <fixtures> --output results/evidence-validator-v2.json"
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"classification": result["classification"], "evidence_consumable": result["evidence_consumable"], "findings": len(result["findings"]), "output": str(args.output)}, sort_keys=True))
    return 0 if result["classification"] != "invalid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
