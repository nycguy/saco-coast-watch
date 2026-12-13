#!/usr/bin/env python3
"""Phase 3 QA-001 / NOTIFY-004 evidence contract v3.

This module is browser-independent. It validates either a complete blocked
ledger or complete measured evidence, but never promotes blocked, unknown,
fixture-only, self-consistent, or partially observed records to acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse


V3_VERSION = "3.0.0"
CONTRACT_ID = "qa001-notify004-phase3-p3b-evidence-contract-v3"
SOURCE_SHA = "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a"
CANDIDATE_ID = "sacocast-campaign8-1f3e724c6da1"
BASELINE_SHA = "da1507737261aa5285c3241c6bf4899b4efa15ae"
FIXTURE_SHA = "dc967e2f66de20b701a2733a7fa1a99c67de363ce98d141a6460f57911764d3d"
LEGACY_TREE_SHA = "3f2525eb5f57f54e86f5628326b1c8d61eba8d15157a37b0e4597d626fc3b69c"
EXPECTED_ORIGINS = {"candidate": "http://127.0.0.1:8878", "legacy": "http://127.0.0.1:8765"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")

REQUIRED_CANDIDATE_ASSETS = {
    "research.html": ("text/html",),
    "research.css": ("text/css",),
    "research.mjs": ("text/javascript", "application/javascript"),
    "data/review-candidate.json": ("application/json",),
    "data/publication-manifest.json": ("application/json",),
    "manifest.webmanifest": ("application/manifest+json", "application/json"),
    "push-sw.js": ("text/javascript", "application/javascript"),
}

ROUTE_CASES = {
    "route-positive_candidate": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/research.html", "condition": "none"},
    "route-wrong_legacy_root": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/index.html", "condition": "wrong_legacy_root"},
    "route-stale_candidate_marker": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/research.html", "condition": "stale_candidate_marker"},
    "route-mismatched_manifest_assets": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/research.html", "condition": "mismatched_manifest_assets"},
    "route-missing_required_asset": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/research.html", "condition": "missing_required_asset"},
    "route-redirect_wrong_origin": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/redirect-to-legacy", "condition": "redirect_wrong_origin"},
    "route-error_non_html": {"route_kind": "candidate-transport", "viewport": {"width": 1440, "height": 1000}, "path": "/error-route", "condition": "error_non_html"},
}
MAP_CASES = {}
for _scenario in ("all_success", "partial_mixed", "corrupt_response", "bounded_delay", "all_fail", "recovery_retry"):
    for _width in (390, 1440):
        MAP_CASES[f"map-{_scenario}-{_width}"] = {
            "route_kind": "legacy-map",
            "viewport": {"width": _width, "height": 900},
            "path": "/index.html",
            "scenario": _scenario,
        }
CASE_SPECS = {**ROUTE_CASES, **MAP_CASES}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def safe_relative(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and str(path) == value


def under(root: Path, relative: str) -> Path | None:
    if not safe_relative(relative):
        return None
    root = root.resolve()
    target = (root / relative).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return None
    return target


def tree_manifest(root: Path) -> tuple[str, int]:
    entries = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            entries.append({"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": sha256_file(path)})
    return sha256_bytes(canonical(entries)), len(entries)


def build_inventory(candidate_root: Path, legacy_root: Path, fixture_root: Path, prior_source_manifest: dict[str, Any]) -> dict[str, Any]:
    publication_path = candidate_root / "data/publication-manifest.json"
    publication = json.loads(publication_path.read_text(encoding="utf-8"))
    candidate_files = {}
    for path in sorted(candidate_root.rglob("*")):
        if path.is_file():
            rel = path.relative_to(candidate_root).as_posix()
            candidate_files[rel] = {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
    legacy_tree, legacy_count = tree_manifest(legacy_root)
    fixture_path = fixture_root / "fixture-manifest.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    return {
        "schema_version": 3,
        "contract_id": CONTRACT_ID,
        "lineage": {
            "assigned_baseline": BASELINE_SHA,
            "candidate_source_sha": SOURCE_SHA,
            "candidate_id": CANDIDATE_ID,
            "candidate_branch": "implementation/coastal-platform-campaign-8",
            "provenance_authentication": "self-consistency only; no external signature inferred",
        },
        "origins": EXPECTED_ORIGINS,
        "candidate": {
            "publication_manifest_sha256": sha256_file(publication_path),
            "publication_dataset_count": len(publication.get("datasets", {})),
            "publication_datasets": publication.get("datasets", {}),
            "required_assets": {
                path: {
                    "status_code": 200,
                    "origin": EXPECTED_ORIGINS["candidate"],
                    "final_url": EXPECTED_ORIGINS["candidate"] + "/" + path,
                    "mime": list(mimes),
                    **candidate_files[path],
                }
                for path, mimes in REQUIRED_CANDIDATE_ASSETS.items()
                if path in candidate_files
            },
            "complete_file_inventory": candidate_files,
        },
        "legacy_scope": {
            "route_kind": "legacy-map",
            "artifact_tree_sha256": legacy_tree,
            "file_count": legacy_count,
            "historical_expected_tree_sha256": prior_source_manifest.get("legacy", {}).get("artifact_sha256"),
            "required_assets": {path: prior_source_manifest.get("assets", {}).get(path) for path in ("index.html", "js/map.js", "js/vendor/leaflet-1.9.4.js")},
        },
        "fixtures": {
            "fixture_id": fixture.get("fixture_id"),
            "manifest_sha256": sha256_file(fixture_path),
            "historical_manifest_sha256": FIXTURE_SHA,
            "files": fixture.get("files", {}),
            "synthetic_only": True,
        },
        "case_ids": sorted(CASE_SPECS),
        "browser_invoked": False,
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
    }


def expected_lineage(case: dict[str, Any], inventory: dict[str, Any]) -> bool:
    lineage = case.get("candidate_lineage", {})
    return (
        lineage.get("candidate_source_sha") == inventory["lineage"]["candidate_source_sha"]
        and lineage.get("candidate_id") == inventory["lineage"]["candidate_id"]
        and lineage.get("publication_manifest_sha256") == inventory["candidate"]["publication_manifest_sha256"]
    )


def validate_inventory(inventory: dict[str, Any], candidate_root: Path, legacy_root: Path, fixture_root: Path) -> list[str]:
    findings = []
    if inventory.get("lineage", {}).get("candidate_source_sha") != SOURCE_SHA:
        findings.append("candidate lineage source SHA is not the registered v1.3 pin")
    if inventory.get("lineage", {}).get("candidate_id") != CANDIDATE_ID:
        findings.append("candidate lineage ID is not the registered v1.3 ID")
    publication = candidate_root / "data/publication-manifest.json"
    expected_pub = inventory.get("candidate", {}).get("publication_manifest_sha256")
    if not publication.is_file() or sha256_file(publication) != expected_pub:
        findings.append("candidate publication manifest is missing or tampered")
    if inventory.get("candidate", {}).get("publication_dataset_count") != len(inventory.get("candidate", {}).get("publication_datasets", {})):
        findings.append("candidate publication dataset inventory is incomplete")
    listed_files = inventory.get("candidate", {}).get("complete_file_inventory", {})
    actual_files = {path.relative_to(candidate_root).as_posix(): path for path in candidate_root.rglob("*") if path.is_file()}
    if set(listed_files) != set(actual_files):
        findings.append("candidate complete file inventory does not match the artifact tree")
    for relative, expected in listed_files.items():
        path = under(candidate_root, relative)
        if path is None or not path.is_file():
            findings.append(f"candidate complete asset missing or outside root: {relative}")
        elif path.stat().st_size != expected.get("bytes") or sha256_file(path) != expected.get("sha256"):
            findings.append(f"candidate complete asset hash/byte mismatch: {relative}")
    for relative, expected in inventory.get("candidate", {}).get("required_assets", {}).items():
        path = under(candidate_root, relative)
        if path is None or not path.is_file():
            findings.append(f"candidate asset missing or outside root: {relative}")
        elif path.stat().st_size != expected.get("bytes") or sha256_file(path) != expected.get("sha256"):
            findings.append(f"candidate asset hash/byte mismatch: {relative}")
    actual_legacy, actual_count = tree_manifest(legacy_root)
    legacy = inventory.get("legacy_scope", {})
    if actual_legacy != legacy.get("artifact_tree_sha256") or actual_count != legacy.get("file_count"):
        findings.append("legacy scope tree inventory mismatch")
    if actual_legacy != LEGACY_TREE_SHA:
        findings.append("legacy scope does not match the registered immutable tree hash")
    fixture_path = fixture_root / "fixture-manifest.json"
    if not fixture_path.is_file() or sha256_file(fixture_path) != inventory.get("fixtures", {}).get("manifest_sha256"):
        findings.append("fixture manifest missing or tampered")
    if not fixture_path.is_file() or sha256_file(fixture_path) != FIXTURE_SHA:
        findings.append("fixture manifest does not match the registered immutable fixture hash")
    if inventory.get("fixtures", {}).get("historical_manifest_sha256") != FIXTURE_SHA:
        findings.append("historical immutable fixture hash was not preserved")
    return findings


def nonnegative_metrics(metrics: Any) -> bool:
    if not isinstance(metrics, dict):
        return False
    keys = ("requests", "responses", "decoded_tiles", "rendered_tiles", "error_count", "pending_count", "retries")
    if any(not isinstance(metrics.get(key), int) or metrics[key] < 0 for key in keys):
        return False
    if metrics["responses"] + metrics["pending_count"] > metrics["requests"]:
        return False
    if metrics["decoded_tiles"] > metrics["responses"] or metrics["rendered_tiles"] > metrics["decoded_tiles"] or metrics["error_count"] > metrics["responses"]:
        return False
    return True


def validate_case(case: dict[str, Any], inventory: dict[str, Any], evidence_root: Path) -> list[str]:
    findings = []
    case_id = case.get("case_id", "<missing>")
    spec = CASE_SPECS.get(case_id)
    if spec is None:
        return [f"{case_id}: unexpected case identity"]
    if case.get("viewport") != spec["viewport"] or case.get("route_kind") != spec["route_kind"]:
        findings.append(f"{case_id}: route kind or viewport mismatch")
    if not expected_lineage(case, inventory):
        findings.append(f"{case_id}: candidate lineage mismatch")
    if case.get("fixture_manifest_sha256") != inventory["fixtures"]["manifest_sha256"]:
        findings.append(f"{case_id}: fixture manifest pin mismatch")
    for flag, expected in (("production_eligible", False), ("hosted_https_verified", False), ("physical_device_verified", False), ("notify004_accepted", False), ("no_live_delivery", True)):
        if case.get(flag) is not expected:
            findings.append(f"{case_id}: unsafe flag {flag}")
    state = case.get("outcome")
    if state not in {"PASS", "FAIL", "UNKNOWN", "BLOCKED"}:
        findings.append(f"{case_id}: invalid outcome")
        return findings
    observed = case.get("observed", {})
    if state == "BLOCKED":
        if observed.get("status") != "not_executed" or not case.get("failure_reason"):
            findings.append(f"{case_id}: blocked record lacks interruption diagnostic")
        return findings
    if state == "UNKNOWN":
        if observed.get("status") not in {"case_error", "unmeasured_recovery"} or not case.get("failure_reason"):
            findings.append(f"{case_id}: unknown record lacks distinct diagnostic")
        return findings
    if not isinstance(case.get("metrics"), dict) or not nonnegative_metrics(case["metrics"]):
        findings.append(f"{case_id}: metrics are missing, negative or internally inconsistent")
    if not isinstance(observed, dict) or observed.get("status") != "measured":
        findings.append(f"{case_id}: measured result lacks measured status")
    if not isinstance(observed.get("external_requests"), list) or observed.get("permission_calls") != 0 or observed.get("service_workers") != "blocked":
        findings.append(f"{case_id}: origin, permission or service-worker boundary is not fail-closed")
    if not isinstance(observed.get("secure_context"), bool) or observed.get("transport") not in {"http", "https"}:
        findings.append(f"{case_id}: secure-context or transport observation missing")
    if spec["route_kind"] == "candidate-transport":
        expected_origin = inventory["origins"]["candidate"]
        final_url = observed.get("final_url", "")
        if not isinstance(final_url, str):
            findings.append(f"{case_id}: final URL missing")
        if case_id == "route-positive_candidate":
            if final_url != expected_origin + "/research.html" or observed.get("status_code") != 200 or observed.get("mime") != "text/html":
                findings.append(f"{case_id}: exact candidate route/status/MIME not proven")
            assets = observed.get("assets", {})
            for relative, allowed_mimes in REQUIRED_CANDIDATE_ASSETS.items():
                entry = assets.get(relative, {}) if isinstance(assets, dict) else {}
                expected = inventory["candidate"]["required_assets"].get(relative, {})
                if entry.get("status_code") != 200 or entry.get("bytes") != expected.get("bytes") or entry.get("sha256") != expected.get("sha256") or entry.get("final_url") != expected_origin + "/" + relative or entry.get("mime") not in allowed_mimes:
                    findings.append(f"{case_id}: required asset closure failed: {relative}")
            if observed.get("marker", {}).get("candidate_source_sha") != SOURCE_SHA or observed.get("marker", {}).get("candidate_id") != CANDIDATE_ID:
                findings.append(f"{case_id}: candidate marker lineage not proven")
        else:
            condition = spec["condition"]
            if observed.get("injected_condition") != condition:
                findings.append(f"{case_id}: injected condition is not the registered negative condition")
            rejection = observed.get("rejection", {})
            if rejection.get("intended") is not True or rejection.get("condition") != condition or rejection.get("distinguishing_evidence") in (None, ""):
                findings.append(f"{case_id}: negative PASS is not tied to its intended rejection")
    else:
        if observed.get("transport") != "http" or observed.get("origin") != inventory["origins"]["legacy"] or observed.get("path") != "/index.html":
            findings.append(f"{case_id}: legacy map scope/origin/path mismatch")
        metrics = case.get("metrics", {})
        scenario = spec["scenario"]
        if observed.get("injected_fault") != {"all_success": "none", "partial_mixed": "mixed_success_404", "corrupt_response": "corrupt_png_200", "bounded_delay": "bounded_delay", "all_fail": "all_tiles_fail", "recovery_retry": "retry_then_recover"}[scenario]:
            findings.append(f"{case_id}: fault injection is not scenario-specific")
        if scenario == "all_success" and (metrics["error_count"] != 0 or observed.get("fallback_visible") is not False):
            findings.append(f"{case_id}: all-success distinction is inconsistent")
        if scenario in {"partial_mixed", "corrupt_response", "all_fail"} and not observed.get("fallback_visible"):
            findings.append(f"{case_id}: fault-specific fallback evidence is absent")
        if scenario == "bounded_delay" and not (0 <= observed.get("delay_ms", -1) <= 2000):
            findings.append(f"{case_id}: bounded delay is not measured within limits")
        if scenario == "recovery_retry":
            recovery = observed.get("recovery", {})
            if recovery.get("status") != "measured" or not isinstance(recovery.get("recovered"), bool):
                findings.append(f"{case_id}: recovery is unmeasured")
            elif (state == "PASS") != recovery.get("recovered"):
                findings.append(f"{case_id}: recovery verdict disagrees with measured recovered state")
    return findings


def validate_ledger(ledger: dict[str, Any], inventory: dict[str, Any], evidence_root: Path) -> dict[str, Any]:
    findings = []
    cases = ledger.get("cases") if isinstance(ledger, dict) else None
    if not isinstance(cases, list):
        cases = []
        findings.append("ledger cases is not a list")
    ids = [case.get("case_id") for case in cases if isinstance(case, dict)]
    expected = set(CASE_SPECS)
    if len(cases) != len(expected):
        findings.append(f"ledger must contain exactly {len(expected)} cases")
    if len(ids) != len(set(ids)):
        findings.append("duplicate case identities")
    if set(ids) != expected:
        findings.append("missing or extra registered case identities")
    for case in cases:
        if isinstance(case, dict):
            findings.extend(validate_case(case, inventory, evidence_root))
    states = {case.get("outcome") for case in cases if isinstance(case, dict)}
    if "BLOCKED" in states and states != {"BLOCKED"}:
        findings.append("blocked, measured and unknown cases cannot be mixed in one complete ledger")
    if findings:
        classification, consumable = "invalid", False
    elif states == {"BLOCKED"}:
        classification, consumable = "complete_blocked_non_consumable", False
    elif "UNKNOWN" in states:
        classification, consumable = "complete_with_unknown_non_consumable", False
    else:
        classification, consumable = "complete_measured_evidence", True
    return {
        "schema_version": 3,
        "contract_id": CONTRACT_ID,
        "validator_version": V3_VERSION,
        "classification": classification,
        "evidence_consumable": consumable,
        "case_count": len(cases),
        "expected_case_count": len(CASE_SPECS),
        "outcome_counts": {state: sum(case.get("outcome") == state for case in cases if isinstance(case, dict)) for state in ("PASS", "FAIL", "UNKNOWN", "BLOCKED")},
        "findings": findings,
        "browser_invoked": False,
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
    }


def make_blocked_case(case_id: str, inventory: dict[str, Any], reason: str = "browser execution intentionally not performed under registered P3-B scope") -> dict[str, Any]:
    spec = CASE_SPECS[case_id]
    return {
        "case_id": case_id,
        "route_kind": spec["route_kind"],
        "viewport": spec["viewport"],
        "candidate_lineage": {"candidate_source_sha": SOURCE_SHA, "candidate_id": CANDIDATE_ID, "publication_manifest_sha256": inventory["candidate"]["publication_manifest_sha256"]},
        "fixture_manifest_sha256": inventory["fixtures"]["manifest_sha256"],
        "expected": {"path": spec["path"], "condition": spec.get("condition", spec.get("scenario")), "scope_origin": inventory["origins"]["candidate"] if spec["route_kind"] == "candidate-transport" else inventory["origins"]["legacy"]},
        "observed": {"status": "not_executed", "blocker": reason},
        "metrics": {},
        "outcome": "BLOCKED",
        "failure_reason": reason,
        "artifact_hashes": {},
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--legacy-root", type=Path, required=True)
    parser.add_argument("--fixture-root", type=Path, required=True)
    parser.add_argument("--prior-source-manifest", type=Path, required=True)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--evidence-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inventory-output", type=Path)
    args = parser.parse_args()
    prior = json.loads(args.prior_source_manifest.read_text(encoding="utf-8"))
    inventory = build_inventory(args.candidate_root.resolve(), args.legacy_root.resolve(), args.fixture_root.resolve(), prior)
    inventory["portable_roots"] = {"candidate": "runtime-supplied", "legacy": "runtime-supplied", "fixtures": "runtime-supplied"}
    inventory_findings = validate_inventory(inventory, args.candidate_root.resolve(), args.legacy_root.resolve(), args.fixture_root.resolve())
    if args.inventory_output:
        args.inventory_output.write_text(json.dumps(inventory, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.ledger:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        result = validate_ledger(ledger, inventory, (args.evidence_root or args.ledger.parent.parent).resolve())
        result["findings"] = inventory_findings + result["findings"]
        if inventory_findings:
            result["classification"] = "invalid"
            result["evidence_consumable"] = False
    else:
        result = {"schema_version": 3, "contract_id": CONTRACT_ID, "classification": "inventory_only" if not inventory_findings else "invalid", "evidence_consumable": False, "findings": inventory_findings}
    result["inventory_sha256"] = sha256_bytes(canonical(inventory))
    result["prior_source_manifest_sha256"] = sha256_file(args.prior_source_manifest)
    result["original_ledgers_preserved"] = True
    result["command"] = "python3 evidence_contract_v3.py --candidate-root <candidate-v1.3> --legacy-root <legacy> --fixture-root <fixtures> --prior-source-manifest results/source-manifest.json --ledger <v3-ledger> --output results/evidence-contract-v3.json"
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"classification": result["classification"], "evidence_consumable": result["evidence_consumable"], "findings": len(result["findings"])}, sort_keys=True))
    return 0 if result["classification"] != "invalid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
