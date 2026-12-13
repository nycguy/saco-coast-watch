#!/usr/bin/env python3
"""Browser-independent, append-only checkpoint runner for evidence contract v3."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import evidence_contract_v3 as contract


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


def atomic_create(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise RunnerError(f"refusing to overwrite existing checkpoint/output: {path}")
    temp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    try:
        with temp.open("x", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if temp.exists():
            temp.unlink()


def create_run(run_root: Path, inventory: dict[str, Any], run_id: str) -> dict[str, Any]:
    run_root = run_root.resolve()
    run_root.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 3,
        "runner_version": "3.0.0",
        "run_id": run_id,
        "contract_id": contract.CONTRACT_ID,
        "case_ids": sorted(contract.CASE_SPECS),
        "candidate_lineage": {
            "candidate_source_sha": inventory["lineage"]["candidate_source_sha"],
            "candidate_id": inventory["lineage"]["candidate_id"],
            "publication_manifest_sha256": inventory["candidate"]["publication_manifest_sha256"],
        },
        "inventory_sha256": digest(inventory),
        "portable_roots": {"candidate": "runtime-supplied", "legacy": "runtime-supplied", "fixtures": "runtime-supplied"},
        "provenance": {"browser_invoked": False, "runtime_install_attempted": False, "network_contacted": False, "live_delivery": False},
    }
    atomic_create(run_root / "run.json", manifest)
    (run_root / "checkpoints").mkdir()
    return manifest


def load_run(run_root: Path) -> dict[str, Any]:
    run = read_json(run_root / "run.json")
    if run.get("schema_version") != 3 or run.get("contract_id") != contract.CONTRACT_ID:
        raise RunnerError("unsupported or mismatched run manifest")
    return run


def record_case(run_root: Path, receipt: dict[str, Any]) -> dict[str, Any]:
    run = load_run(run_root)
    case_id = receipt.get("case_id")
    if case_id not in set(run.get("case_ids", [])) or case_id not in contract.CASE_SPECS:
        raise RunnerError(f"case is not registered for this run: {case_id}")
    if receipt.get("run_id") not in (None, run.get("run_id")):
        raise RunnerError("receipt run identity mismatch")
    receipt = dict(receipt)
    receipt["run_id"] = run["run_id"]
    lineage = receipt.get("candidate_lineage", {})
    if lineage != run.get("candidate_lineage"):
        raise RunnerError("receipt candidate lineage mismatch")
    checkpoint = run_root / "checkpoints" / f"{case_id}.json"
    envelope = {"schema_version": 3, "run_id": run["run_id"], "case_id": case_id, "receipt_sha256": digest(receipt), "receipt": receipt}
    atomic_create(checkpoint, envelope)
    return envelope


def resume_run(run_root: Path) -> dict[str, Any]:
    run = load_run(run_root)
    expected = set(run.get("case_ids", []))
    seen: dict[str, dict[str, Any]] = {}
    checkpoint_dir = run_root / "checkpoints"
    for path in sorted(checkpoint_dir.glob("*.json")):
        envelope = read_json(path)
        case_id = envelope.get("case_id")
        receipt = envelope.get("receipt")
        if case_id not in expected or case_id not in contract.CASE_SPECS:
            raise RunnerError(f"unknown checkpoint identity: {path.name}")
        if case_id in seen:
            raise RunnerError(f"duplicate checkpoint identity: {case_id}")
        if envelope.get("run_id") != run.get("run_id") or not isinstance(receipt, dict) or receipt.get("run_id") != run.get("run_id"):
            raise RunnerError(f"checkpoint run identity mismatch: {path.name}")
        if envelope.get("receipt_sha256") != digest(receipt):
            raise RunnerError(f"checkpoint receipt hash mismatch: {path.name}")
        if receipt.get("candidate_lineage") != run.get("candidate_lineage"):
            raise RunnerError(f"checkpoint candidate lineage mismatch: {path.name}")
        seen[case_id] = receipt
    return {"run_id": run["run_id"], "completed": sorted(seen), "missing": sorted(expected - set(seen)), "receipts": seen}


def finalize_run(run_root: Path, output_ledger: Path) -> dict[str, Any]:
    state = resume_run(run_root)
    if state["missing"]:
        raise RunnerError("cannot finalize incomplete run: " + ", ".join(state["missing"]))
    run = load_run(run_root)
    ledger = {
        "schema_version": 3,
        "contract_id": contract.CONTRACT_ID,
        "producer": "durable_runner_v3",
        "run_id": run["run_id"],
        "candidate_lineage": run["candidate_lineage"],
        "provenance": run["provenance"],
        "cases": [state["receipts"][case_id] for case_id in sorted(state["receipts"])],
    }
    atomic_create(output_ledger, ledger)
    return ledger


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-blocked", action="store_true")
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    try:
        if args.resume:
            print(json.dumps(resume_run(args.run_root), sort_keys=True))
            return 0
        if not args.prepare_blocked or not args.inventory or not args.ledger:
            parser.error("--prepare-blocked requires --inventory and --ledger")
        inventory = read_json(args.inventory)
        create_run(args.run_root, inventory, args.run_id)
        for case_id in sorted(contract.CASE_SPECS):
            receipt = contract.make_blocked_case(case_id, inventory)
            record_case(args.run_root, receipt)
        finalize_run(args.run_root, args.ledger)
        print(json.dumps({"run_id": args.run_id, "case_count": len(contract.CASE_SPECS), "classification": "blocked ledger prepared", "browser_invoked": False}, sort_keys=True))
        return 0
    except RunnerError as exc:
        print(f"runner error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
