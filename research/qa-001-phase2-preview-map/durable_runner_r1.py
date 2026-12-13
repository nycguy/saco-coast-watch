#!/usr/bin/env python3
"""Append-only, create-only durable runner for QA-001 P3-B-R1."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import evidence_contract_r1 as contract


class RunnerError(RuntimeError):
    pass


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RunnerError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise RunnerError(f"JSON object required: {path}")
    return value


def atomic_create_only(path: Path, value: dict[str, Any]) -> None:
    """Publish once without replacement, including under cooperative races."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".pending", dir=path.parent)
    temp = Path(temp_name)
    try:
        payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
        with os.fdopen(temp_fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temp, path)
        except FileExistsError as exc:
            raise RunnerError(f"refusing to overwrite existing publication: {path}") from exc
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            temp.unlink()
        except FileNotFoundError:
            pass


def _run_manifest(run_root: Path, run_id: str, inventory: dict[str, Any], inventory_sha256: str, authority_sha256: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "runner_version": contract.R1_VERSION,
        "contract_id": contract.R1_CONTRACT_ID,
        "run_id": run_id,
        "run_path": run_root.name,
        "inventory_sha256": inventory_sha256,
        "authority_sha256": authority_sha256,
        "candidate_lineage": contract.expected_lineage(inventory, {"candidate_source_sha": contract.v3.SOURCE_SHA, "candidate_id": contract.v3.CANDIDATE_ID, "publication_manifest_sha256": inventory["candidate"]["publication_manifest_sha256"]}),
        "case_ids": sorted(contract.v3.CASE_SPECS),
        "provenance": {"browser_invoked": False, "runtime_install_attempted": False, "network_contacted": False, "live_delivery": False},
    }


def create_run(run_root: Path, run_id: str, fixed_inventory_path: Path, authority_path: Path) -> dict[str, Any]:
    if not contract.SAFE_ID.fullmatch(run_id):
        raise RunnerError("run ID is not safe")
    if run_root.exists():
        raise RunnerError(f"refusing to reuse existing run root: {run_root}")
    authority, findings = contract.validate_authority(authority_path, fixed_inventory_path)
    if findings or authority is None:
        raise RunnerError("cannot create run with invalid authority: " + "; ".join(findings))
    inventory = read_json(fixed_inventory_path)
    run_root.mkdir(parents=True, exist_ok=False)
    manifest = _run_manifest(run_root, run_id, inventory, contract.R1_FIXED_INVENTORY_SHA256, contract.R1_AUTHORITY_SHA256)
    atomic_create_only(run_root / "run.json", manifest)
    (run_root / "checkpoints").mkdir()
    return manifest


def load_run(run_root: Path) -> dict[str, Any]:
    if run_root.name == "" or not run_root.is_dir():
        raise RunnerError("run root is missing")
    run = read_json(run_root / "run.json")
    if run.get("schema_version") != 1 or run.get("contract_id") != contract.R1_CONTRACT_ID or run.get("run_path") != run_root.name:
        raise RunnerError("run manifest or outer run path identity mismatch")
    if not isinstance(run.get("run_id"), str) or not contract.SAFE_ID.fullmatch(run["run_id"]):
        raise RunnerError("run manifest has invalid run ID")
    if run.get("inventory_sha256") != contract.R1_FIXED_INVENTORY_SHA256 or run.get("authority_sha256") != contract.R1_AUTHORITY_SHA256:
        raise RunnerError("run manifest authority or fixed inventory mismatch")
    if run.get("case_ids") != sorted(contract.v3.CASE_SPECS):
        raise RunnerError("run manifest case identity set mismatch")
    return run


def record_case(run_root: Path, receipt: dict[str, Any]) -> dict[str, Any]:
    run = load_run(run_root)
    case_id = receipt.get("case_id")
    if case_id not in set(run["case_ids"]):
        raise RunnerError(f"case is not registered: {case_id}")
    expected_filename = f"{run['run_id']}--{case_id}.json"
    expected_path = f"checkpoints/{expected_filename}"
    if receipt.get("run_id") != run["run_id"] or receipt.get("checkpoint_path") != expected_path or receipt.get("inventory_sha256") != run["inventory_sha256"]:
        raise RunnerError("receipt run, inventory or inner path identity mismatch")
    if receipt.get("candidate_lineage") != run["candidate_lineage"]:
        raise RunnerError("receipt candidate lineage mismatch")
    checkpoint = run_root / "checkpoints" / expected_filename
    envelope = {
        "schema_version": 1,
        "run_id": run["run_id"],
        "inventory_sha256": run["inventory_sha256"],
        "case_id": case_id,
        "checkpoint_path": expected_path,
        "receipt_sha256": digest(receipt),
        "receipt": receipt,
    }
    atomic_create_only(checkpoint, envelope)
    return envelope


def resume_run(run_root: Path) -> dict[str, Any]:
    run = load_run(run_root)
    expected = set(run["case_ids"])
    seen: dict[str, dict[str, Any]] = {}
    checkpoint_dir = run_root / "checkpoints"
    for path in sorted(checkpoint_dir.glob("*.json")):
        expected_name = path.name
        envelope = read_json(path)
        case_id = envelope.get("case_id")
        expected_path = f"checkpoints/{run['run_id']}--{case_id}.json"
        receipt = envelope.get("receipt")
        if case_id not in expected or expected_name != f"{run['run_id']}--{case_id}.json" or case_id in seen:
            raise RunnerError(f"checkpoint filename or case identity mismatch: {path.name}")
        if envelope.get("schema_version") != 1 or envelope.get("run_id") != run["run_id"] or envelope.get("inventory_sha256") != run["inventory_sha256"] or envelope.get("checkpoint_path") != expected_path or not isinstance(receipt, dict):
            raise RunnerError(f"checkpoint outer identity mismatch: {path.name}")
        if receipt.get("run_id") != run["run_id"] or receipt.get("checkpoint_path") != expected_path or receipt.get("inventory_sha256") != run["inventory_sha256"] or receipt.get("candidate_lineage") != run["candidate_lineage"]:
            raise RunnerError(f"checkpoint inner identity mismatch: {path.name}")
        if envelope.get("receipt_sha256") != digest(receipt):
            raise RunnerError(f"checkpoint receipt digest mismatch: {path.name}")
        seen[case_id] = receipt
    return {"run_id": run["run_id"], "inventory_sha256": run["inventory_sha256"], "completed": sorted(seen), "missing": sorted(expected - set(seen)), "receipts": seen}


def finalize_run(run_root: Path, output_ledger: Path) -> dict[str, Any]:
    state = resume_run(run_root)
    run = load_run(run_root)
    expected_name = f"{run['run_id']}.ledger.json"
    if output_ledger.parent.resolve() != run_root.resolve() or output_ledger.name != expected_name:
        raise RunnerError("ledger output path is not bound to the run identity")
    if state["missing"]:
        raise RunnerError("cannot finalize incomplete run: " + ", ".join(state["missing"]))
    ledger = {
        "schema_version": 1,
        "contract_id": contract.R1_CONTRACT_ID,
        "run_id": run["run_id"],
        "ledger_filename": output_ledger.name,
        "run_relpath": run_root.name,
        "inventory_sha256": run["inventory_sha256"],
        "candidate_lineage": run["candidate_lineage"],
        "case_ids": sorted(run["case_ids"]),
        "provenance": run["provenance"],
        "cases": [state["receipts"][case_id] for case_id in sorted(state["receipts"])],
    }
    atomic_create_only(output_ledger, ledger)
    return ledger


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-blocked", action="store_true")
    parser.add_argument("--fixed-inventory", type=Path, required=True)
    parser.add_argument("--authority", type=Path, required=True)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if not args.prepare_blocked:
            parser.error("--prepare-blocked is required for the offline producer")
        authority, findings = contract.validate_authority(args.authority, args.fixed_inventory)
        if findings or authority is None:
            raise RunnerError("invalid authority: " + "; ".join(findings))
        inventory = read_json(args.fixed_inventory)
        run = create_run(args.run_root, args.run_id, args.fixed_inventory, args.authority)
        for case_id in sorted(contract.v3.CASE_SPECS):
            checkpoint_path = f"checkpoints/{args.run_id}--{case_id}.json"
            record_case(args.run_root, contract.make_blocked_case(case_id, inventory, authority, args.run_id, checkpoint_path))
        ledger = finalize_run(args.run_root, args.run_root / f"{args.run_id}.ledger.json")
        print(json.dumps({"run_id": run["run_id"], "case_count": len(ledger["cases"]), "classification": "blocked ledger prepared", "browser_invoked": False}, sort_keys=True))
        return 0
    except (RunnerError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"runner error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
