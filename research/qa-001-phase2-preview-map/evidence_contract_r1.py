#!/usr/bin/env python3
"""QA-001 / NOTIFY-004 P3-B-R1 offline evidence-integrity contract.

R1 never derives authority from the candidate, legacy, fixture, or evidence
roots. A separately supplied, hash-pinned authority file and a separately
supplied fixed inventory are required before a measured record can qualify.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

import evidence_contract_v3 as v3


R1_VERSION = "3.1.0-r1"
R1_CONTRACT_ID = "qa001-notify004-phase3-p3b-r1-evidence-integrity"
R1_BASELINE = "01644c62620a08564f1d5ef0bc8b4cea98ce6d25"
R1_AUTHORITY_ID = "qa001-p3b-r1-registered-authority"
R1_AUTHORITY_SHA256 = "a0ccbc7666eb28f4bec5a09176e3cb1ca7142fb17b83b90d985bd0e213a6250a"
R1_FIXED_INVENTORY_SHA256 = "50616b3fc2180e7b4df9e372ae22b5f0e1664e12369a83b6e2ebfd7f8dd7c673"
R1_PRIOR_INVENTORY_BLOB_SHA1 = "62d377208ca51975f2565644d1d3995b42e170c2"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
GENERIC_TEXT = {"error", "rejected", "failed", "failure", "unknown", "placeholder", "simulated", "generic", "ok", "pass"}

NEGATIVE_REJECTION_KIND = {
    "wrong_legacy_root": "origin_or_path_mismatch",
    "stale_candidate_marker": "candidate_lineage_mismatch",
    "mismatched_manifest_assets": "asset_manifest_mismatch",
    "missing_required_asset": "required_asset_missing",
    "redirect_wrong_origin": "origin_or_path_mismatch",
    "error_non_html": "response_status_or_mime_mismatch",
}


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"JSON object required: {path}")
    return value


def safe_relative(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and str(path) == value


def under(root: Path, relative: Any) -> Path | None:
    if not safe_relative(relative):
        return None
    root = root.resolve()
    target = (root / relative).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return None
    return target


def exact_int(value: Any) -> bool:
    return type(value) is int and value >= 0


def placeholder(value: Any) -> bool:
    if not isinstance(value, str):
        return True
    text = value.strip().lower()
    return not text or text in GENERIC_TEXT or len(text) < 8


def expected_lineage(inventory: dict[str, Any], authority: dict[str, Any]) -> dict[str, str]:
    return {
        "candidate_source_sha": authority["candidate_source_sha"],
        "candidate_id": authority["candidate_id"],
        "publication_manifest_sha256": authority["publication_manifest_sha256"],
    }


def validate_authority(authority_path: Path, fixed_inventory_path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    findings: list[str] = []
    try:
        actual_authority_sha = sha256_file(authority_path)
        authority = read_json(authority_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return None, [f"authority unreadable: {exc}"]
    if actual_authority_sha != R1_AUTHORITY_SHA256:
        findings.append("authority file is not the registered immutable authority hash")
    required = {
        "schema_version": 1,
        "authority_id": R1_AUTHORITY_ID,
        "source_checkpoint": R1_BASELINE,
        "prior_inventory_blob_sha1": R1_PRIOR_INVENTORY_BLOB_SHA1,
        "fixed_inventory_sha256": R1_FIXED_INVENTORY_SHA256,
        "candidate_source_sha": v3.SOURCE_SHA,
        "candidate_id": v3.CANDIDATE_ID,
        "publication_manifest_sha256": "024fd2fbab759fe652f3779eb52e672461a0706148c4a69998016b0f65bc0446",
        "fixture_manifest_sha256": v3.FIXTURE_SHA,
        "legacy_tree_sha256": v3.LEGACY_TREE_SHA,
    }
    for key, expected in required.items():
        if authority.get(key) != expected:
            findings.append(f"authority field mismatch: {key}")
    try:
        actual_inventory_sha = sha256_file(fixed_inventory_path)
        fixed_inventory = read_json(fixed_inventory_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return authority, findings + [f"fixed inventory unreadable: {exc}"]
    if actual_inventory_sha != R1_FIXED_INVENTORY_SHA256:
        findings.append("fixed inventory is missing or tampered")
    if fixed_inventory.get("lineage", {}).get("candidate_source_sha") != authority.get("candidate_source_sha"):
        findings.append("fixed inventory candidate source does not match authority")
    if fixed_inventory.get("lineage", {}).get("candidate_id") != authority.get("candidate_id"):
        findings.append("fixed inventory candidate ID does not match authority")
    if fixed_inventory.get("candidate", {}).get("publication_manifest_sha256") != authority.get("publication_manifest_sha256"):
        findings.append("fixed inventory publication manifest does not match authority")
    if fixed_inventory.get("fixtures", {}).get("manifest_sha256") != authority.get("fixture_manifest_sha256"):
        findings.append("fixed inventory fixture hash does not match authority")
    if fixed_inventory.get("legacy_scope", {}).get("artifact_tree_sha256") != authority.get("legacy_tree_sha256"):
        findings.append("fixed inventory legacy tree does not match authority")
    return authority, findings


def validate_fixed_inventory(inventory: dict[str, Any], candidate_root: Path, legacy_root: Path, fixture_root: Path, authority: dict[str, Any]) -> list[str]:
    findings: list[str] = []
    if inventory.get("schema_version") != 3 or inventory.get("contract_id") != v3.CONTRACT_ID:
        findings.append("fixed inventory schema or contract mismatch")
    if inventory.get("lineage", {}).get("candidate_source_sha") != authority["candidate_source_sha"]:
        findings.append("fixed inventory source lineage mismatch")
    if inventory.get("lineage", {}).get("candidate_id") != authority["candidate_id"]:
        findings.append("fixed inventory candidate lineage mismatch")
    listed = inventory.get("candidate", {}).get("complete_file_inventory", {})
    actual = {p.relative_to(candidate_root).as_posix(): p for p in candidate_root.rglob("*") if p.is_file()}
    if set(listed) != set(actual):
        findings.append("candidate actual tree differs from the fixed inventory")
    for relative, expected in listed.items():
        path = under(candidate_root, relative)
        if path is None or not path.is_file():
            findings.append(f"candidate evidence root violation or missing file: {relative}")
        elif type(expected.get("bytes")) is not int or expected["bytes"] != path.stat().st_size or expected.get("sha256") != sha256_file(path):
            findings.append(f"candidate fixed byte/hash mismatch: {relative}")
    legacy_hash, legacy_count = v3.tree_manifest(legacy_root)
    if legacy_hash != authority["legacy_tree_sha256"] or legacy_count != inventory.get("legacy_scope", {}).get("file_count"):
        findings.append("legacy actual tree does not match fixed authority")
    fixture_manifest = fixture_root / "fixture-manifest.json"
    if not fixture_manifest.is_file() or sha256_file(fixture_manifest) != authority["fixture_manifest_sha256"]:
        findings.append("fixture actual bytes do not match fixed authority")
    return findings


def validate_durable_evidence(case: dict[str, Any], evidence_root: Path, allow_simulated: bool = False) -> list[str]:
    findings: list[str] = []
    evidence = case.get("evidence")
    if not isinstance(evidence, dict):
        return [f"{case.get('case_id')}: durable evidence object is missing"]
    if evidence.get("simulated_test_only") is True and not allow_simulated:
        findings.append(f"{case.get('case_id')}: simulated evidence cannot qualify measured status")
    artifacts = evidence.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        findings.append(f"{case.get('case_id')}: durable artifact list is missing or empty")
        artifacts = []
    by_path: dict[str, dict[str, Any]] = {}
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            findings.append(f"{case.get('case_id')}: malformed durable artifact")
            continue
        relative = artifact.get("path")
        if not safe_relative(relative) or relative in by_path:
            findings.append(f"{case.get('case_id')}: unsafe or duplicate durable artifact path")
            continue
        path = under(evidence_root, relative)
        if path is None or not path.is_file():
            findings.append(f"{case.get('case_id')}: durable artifact missing or outside evidence root: {relative}")
            continue
        if type(artifact.get("bytes")) is not int or artifact["bytes"] <= 0 or artifact["bytes"] != path.stat().st_size:
            findings.append(f"{case.get('case_id')}: durable artifact byte count is not verified: {relative}")
        if not isinstance(artifact.get("sha256"), str) or not HEX64.fullmatch(artifact["sha256"]) or artifact["sha256"] != sha256_file(path):
            findings.append(f"{case.get('case_id')}: durable artifact digest mismatch: {relative}")
        by_path[relative] = artifact
    metrics = case.get("metrics", {})
    response_evidence = case.get("observed", {}).get("response_evidence")
    if not isinstance(response_evidence, list) or len(response_evidence) != metrics.get("responses"):
        findings.append(f"{case.get('case_id')}: response evidence is not exactly linked to response count")
        response_evidence = []
    seen_indexes: set[int] = set()
    for response in response_evidence:
        if not isinstance(response, dict) or type(response.get("request_index")) is not int or response["request_index"] in seen_indexes:
            findings.append(f"{case.get('case_id')}: malformed or duplicate response request index")
            continue
        seen_indexes.add(response["request_index"])
        artifact = by_path.get(response.get("evidence_path"))
        if artifact is None or response.get("bytes") != artifact.get("bytes") or response.get("sha256") != artifact.get("sha256"):
            findings.append(f"{case.get('case_id')}: response is not linked to verified durable bytes")
    requests = case.get("observed", {}).get("external_requests")
    if not isinstance(requests, list) or len(requests) != metrics.get("requests"):
        findings.append(f"{case.get('case_id')}: request records are not exactly linked to request count")
    elif any(not isinstance(request, dict) or placeholder(request.get("url")) for request in requests):
        findings.append(f"{case.get('case_id')}: request records are missing concrete URLs")
    return findings


def validate_case(case: dict[str, Any], inventory: dict[str, Any], authority: dict[str, Any], evidence_root: Path, allow_simulated: bool = False) -> list[str]:
    findings: list[str] = []
    case_id = case.get("case_id", "<missing>")
    spec = v3.CASE_SPECS.get(case_id)
    if spec is None:
        return [f"{case_id}: unexpected case identity"]
    if case.get("inventory_sha256") != R1_FIXED_INVENTORY_SHA256:
        findings.append(f"{case_id}: fixed inventory digest is absent or wrong")
    if case.get("candidate_lineage") != expected_lineage(inventory, authority):
        findings.append(f"{case_id}: candidate lineage is not authority-bound")
    if case.get("fixture_manifest_sha256") != authority["fixture_manifest_sha256"]:
        findings.append(f"{case_id}: fixture authority pin mismatch")
    if case.get("route_kind") != spec["route_kind"] or case.get("viewport") != spec["viewport"]:
        findings.append(f"{case_id}: exact route kind or viewport mismatch")
    for flag, expected in (("production_eligible", False), ("hosted_https_verified", False), ("physical_device_verified", False), ("notify004_accepted", False), ("no_live_delivery", True)):
        if case.get(flag) is not expected:
            findings.append(f"{case_id}: unsafe flag {flag}")
    state = case.get("outcome")
    observed = case.get("observed")
    if state == "BLOCKED":
        if not isinstance(observed, dict) or observed.get("status") != "not_executed" or placeholder(case.get("failure_reason")):
            findings.append(f"{case_id}: blocked record lacks a concrete diagnostic")
        return findings
    if state == "UNKNOWN":
        if not isinstance(observed, dict) or observed.get("status") not in {"case_error", "unmeasured_recovery"} or placeholder(case.get("failure_reason")):
            findings.append(f"{case_id}: unknown record lacks a concrete diagnostic")
        return findings
    if state not in {"PASS", "FAIL"}:
        findings.append(f"{case_id}: invalid outcome")
        return findings
    metrics = case.get("metrics")
    metric_keys = ("requests", "responses", "decoded_tiles", "rendered_tiles", "error_count", "pending_count", "retries")
    if not isinstance(metrics, dict) or any(not exact_int(metrics.get(key)) for key in metric_keys):
        findings.append(f"{case_id}: counters must be actual nonnegative integers")
    else:
        if metrics["requests"] <= 0 or metrics["responses"] + metrics["pending_count"] != metrics["requests"]:
            findings.append(f"{case_id}: request/response/pending relationship is not meaningful")
        if metrics["decoded_tiles"] > metrics["responses"] or metrics["rendered_tiles"] > metrics["decoded_tiles"] or metrics["error_count"] > metrics["responses"] or metrics["retries"] > metrics["requests"]:
            findings.append(f"{case_id}: tile/error/retry counters are inconsistent")
    if not isinstance(observed, dict) or observed.get("status") != "measured":
        findings.append(f"{case_id}: measured status lacks measured observation")
    if not isinstance(observed, dict) or not isinstance(observed.get("external_requests"), list) or observed.get("permission_calls") != 0 or observed.get("service_workers") != "blocked":
        findings.append(f"{case_id}: transport or permission boundary is not fail-closed")
    if not isinstance(observed, dict) or type(observed.get("secure_context")) is not bool or observed.get("transport") not in {"http", "https"}:
        findings.append(f"{case_id}: secure-context/transport observation is invalid")
    findings.extend(validate_durable_evidence(case, evidence_root, allow_simulated))
    artifact_paths = {artifact.get("path") for artifact in case.get("evidence", {}).get("artifacts", []) if isinstance(artifact, dict)}
    if spec["route_kind"] == "candidate-transport":
        if observed.get("route_scope") != "candidate" or observed.get("final_url") != v3.EXPECTED_ORIGINS["candidate"] + spec["path"]:
            findings.append(f"{case_id}: candidate route identity is not exact")
        if case_id == "route-positive_candidate":
            if observed.get("status_code") != 200 or observed.get("mime") != "text/html":
                findings.append(f"{case_id}: candidate success status or MIME is not exact")
            marker = observed.get("marker", {})
            if marker.get("candidate_source_sha") != authority["candidate_source_sha"] or marker.get("candidate_id") != authority["candidate_id"]:
                findings.append(f"{case_id}: candidate marker is not authority-bound")
            assets = observed.get("assets")
            if not isinstance(assets, dict):
                findings.append(f"{case_id}: required asset observations are missing")
            else:
                for relative, allowed_mimes in v3.REQUIRED_CANDIDATE_ASSETS.items():
                    expected = inventory.get("candidate", {}).get("required_assets", {}).get(relative, {})
                    entry = assets.get(relative, {})
                    if entry.get("status_code") != 200 or entry.get("final_url") != v3.EXPECTED_ORIGINS["candidate"] + "/" + relative or entry.get("bytes") != expected.get("bytes") or entry.get("sha256") != expected.get("sha256") or entry.get("mime") not in allowed_mimes or entry.get("evidence_path") not in artifact_paths:
                        findings.append(f"{case_id}: required asset closure failed: {relative}")
        else:
            condition = spec["condition"]
            rejection = observed.get("rejection", {})
            if observed.get("injected_condition") != condition or rejection.get("intended") is not True or rejection.get("condition") != condition or rejection.get("kind") != NEGATIVE_REJECTION_KIND[condition] or placeholder(rejection.get("distinguishing_evidence")) or rejection.get("evidence_path") not in artifact_paths:
                findings.append(f"{case_id}: negative rejection is generic or not tied to the injected fault")
    else:
        if observed.get("route_scope") != "legacy-map" or observed.get("origin") != v3.EXPECTED_ORIGINS["legacy"] or observed.get("path") != "/index.html":
            findings.append(f"{case_id}: legacy route identity is not exact")
        fault = {"all_success": "none", "partial_mixed": "mixed_success_404", "corrupt_response": "corrupt_png_200", "bounded_delay": "bounded_delay", "all_fail": "all_tiles_fail", "recovery_retry": "retry_then_recover"}[spec["scenario"]]
        if observed.get("injected_fault") != fault:
            findings.append(f"{case_id}: exact fault is not recorded")
        if spec["scenario"] == "all_success" and (metrics.get("error_count") != 0 or observed.get("fallback_visible") is not False):
            findings.append(f"{case_id}: all-success observation is inconsistent")
        if spec["scenario"] in {"partial_mixed", "corrupt_response", "all_fail"} and observed.get("fallback_visible") is not True:
            findings.append(f"{case_id}: fault-specific fallback is not observed")
        if spec["scenario"] == "bounded_delay" and (type(observed.get("delay_ms")) is not int or not 0 <= observed["delay_ms"] <= 2000):
            findings.append(f"{case_id}: bounded delay is not an actual measurement")
        if spec["scenario"] == "recovery_retry":
            recovery = observed.get("recovery", {})
            if recovery.get("status") != "measured" or type(recovery.get("recovered")) is not bool or not exact_int(recovery.get("attempts")) or recovery["attempts"] < 1 or recovery.get("initial_evidence_path") not in artifact_paths or recovery.get("recovery_evidence_path") not in artifact_paths:
                findings.append(f"{case_id}: recovery lacks durable measured observations")
            elif (state == "PASS") != recovery["recovered"]:
                findings.append(f"{case_id}: recovery outcome disagrees with observation")
    return findings


def make_blocked_case(case_id: str, inventory: dict[str, Any], authority: dict[str, Any], run_id: str, checkpoint_path: str) -> dict[str, Any]:
    spec = v3.CASE_SPECS[case_id]
    return {
        "case_id": case_id,
        "run_id": run_id,
        "checkpoint_path": checkpoint_path,
        "route_kind": spec["route_kind"],
        "viewport": spec["viewport"],
        "candidate_lineage": expected_lineage(inventory, authority),
        "inventory_sha256": R1_FIXED_INVENTORY_SHA256,
        "fixture_manifest_sha256": authority["fixture_manifest_sha256"],
        "expected": {"path": spec["path"], "condition": spec.get("condition", spec.get("scenario")), "scope_origin": v3.EXPECTED_ORIGINS["candidate"] if spec["route_kind"] == "candidate-transport" else v3.EXPECTED_ORIGINS["legacy"]},
        "observed": {"status": "not_executed", "blocker": "browser execution intentionally excluded by registered R1 offline-only scope"},
        "metrics": {},
        "outcome": "BLOCKED",
        "failure_reason": "browser execution excluded by registered R1 offline-only scope",
        "artifact_hashes": {},
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


def validate_ledger(ledger: dict[str, Any], ledger_path: Path, evidence_root: Path, inventory: dict[str, Any], authority: dict[str, Any], allow_simulated: bool = False) -> dict[str, Any]:
    findings: list[str] = []
    run_id = ledger.get("run_id")
    if ledger.get("schema_version") != 1 or ledger.get("contract_id") != R1_CONTRACT_ID or not isinstance(run_id, str) or not SAFE_ID.fullmatch(run_id):
        findings.append("ledger schema, contract or run identity is invalid")
    expected_ledger_name = f"{run_id}.ledger.json" if isinstance(run_id, str) else ""
    if ledger.get("ledger_filename") != ledger_path.name or ledger_path.name != expected_ledger_name:
        findings.append("ledger outer path identity mismatch")
    if ledger.get("run_relpath") != ledger_path.parent.name:
        findings.append("ledger run path identity mismatch")
    if ledger.get("inventory_sha256") != R1_FIXED_INVENTORY_SHA256 or ledger.get("candidate_lineage") != expected_lineage(inventory, authority):
        findings.append("ledger authority or inventory identity mismatch")
    cases = ledger.get("cases")
    expected_ids = set(v3.CASE_SPECS)
    if ledger.get("case_ids") != sorted(expected_ids):
        findings.append("ledger case identity manifest mismatch")
    if not isinstance(cases, list) or len(cases) != len(expected_ids):
        findings.append("ledger does not contain the exact registered case count")
        cases = cases if isinstance(cases, list) else []
    ids = [c.get("case_id") for c in cases if isinstance(c, dict)]
    if set(ids) != expected_ids or len(ids) != len(set(ids)):
        findings.append("ledger case identities are missing, extra or duplicated")
    run_root = ledger_path.parent
    for case in cases:
        if not isinstance(case, dict):
            findings.append("ledger contains a malformed case")
            continue
        case_id = case.get("case_id")
        expected_checkpoint = f"checkpoints/{run_id}--{case_id}.json"
        if case.get("checkpoint_path") != expected_checkpoint:
            findings.append(f"{case_id}: inner checkpoint path identity mismatch")
        checkpoint = under(run_root, case.get("checkpoint_path"))
        if checkpoint is None or not checkpoint.is_file():
            findings.append(f"{case_id}: durable checkpoint is missing")
        else:
            try:
                envelope = read_json(checkpoint)
                if envelope.get("checkpoint_path") != expected_checkpoint or envelope.get("run_id") != run_id or envelope.get("case_id") != case_id or envelope.get("inventory_sha256") != R1_FIXED_INVENTORY_SHA256 or envelope.get("receipt_sha256") != sha256_bytes(canonical(case)) or envelope.get("receipt") != case:
                    findings.append(f"{case_id}: inner/outer checkpoint identity or receipt digest mismatch")
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                findings.append(f"{case_id}: checkpoint is malformed: {exc}")
        findings.extend(validate_case(case, inventory, authority, evidence_root, allow_simulated))
    states = {c.get("outcome") for c in cases if isinstance(c, dict)}
    if "BLOCKED" in states and states != {"BLOCKED"}:
        findings.append("blocked and measured/unknown cases cannot be mixed")
    if findings:
        classification, consumable = "invalid", False
    elif states == {"BLOCKED"}:
        classification, consumable = "complete_blocked_non_consumable", False
    elif "UNKNOWN" in states:
        classification, consumable = "complete_with_unknown_non_consumable", False
    else:
        classification, consumable = "complete_measured_evidence", True
    return {
        "schema_version": 1,
        "contract_id": R1_CONTRACT_ID,
        "validator_version": R1_VERSION,
        "classification": classification,
        "evidence_consumable": consumable,
        "case_count": len(cases),
        "expected_case_count": len(v3.CASE_SPECS),
        "outcome_counts": {state: sum(c.get("outcome") == state for c in cases if isinstance(c, dict)) for state in ("PASS", "FAIL", "UNKNOWN", "BLOCKED")},
        "findings": findings,
        "authority_sha256": R1_AUTHORITY_SHA256,
        "fixed_inventory_sha256": R1_FIXED_INVENTORY_SHA256,
        "browser_invoked": False,
        "runtime_install_attempted": False,
        "network_contacted": False,
        "production_eligible": False,
        "notify004_accepted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--authority", type=Path, required=True)
    parser.add_argument("--fixed-inventory", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--legacy-root", type=Path, required=True)
    parser.add_argument("--fixture-root", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    authority, findings = validate_authority(args.authority, args.fixed_inventory)
    if authority is None:
        authority = {}
    try:
        inventory = read_json(args.fixed_inventory)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        findings.append(f"fixed inventory unreadable: {exc}")
        inventory = {}
    if authority:
        findings.extend(validate_fixed_inventory(inventory, args.candidate_root.resolve(), args.legacy_root.resolve(), args.fixture_root.resolve(), authority))
    if findings:
        result = {"schema_version": 1, "contract_id": R1_CONTRACT_ID, "validator_version": R1_VERSION, "classification": "invalid", "evidence_consumable": False, "case_count": 0, "expected_case_count": len(v3.CASE_SPECS), "outcome_counts": {}, "findings": findings, "authority_sha256": R1_AUTHORITY_SHA256, "fixed_inventory_sha256": R1_FIXED_INVENTORY_SHA256, "browser_invoked": False, "runtime_install_attempted": False, "network_contacted": False, "production_eligible": False, "notify004_accepted": False}
    else:
        result = validate_ledger(read_json(args.ledger), args.ledger.resolve(), args.evidence_root.resolve(), inventory, authority)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"classification": result["classification"], "evidence_consumable": result["evidence_consumable"], "findings": len(result["findings"])}, sort_keys=True))
    return 0 if result["classification"] != "invalid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
