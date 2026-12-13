#!/usr/bin/env python3
"""Offline deterministic regressions for the P3-B-R1 integrity correction."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import durable_runner_r1 as runner
import evidence_contract_r1 as contract


PACKAGE = HERE
R1_ROOT = PACKAGE / "results" / "r1"
AUTHORITY_PATH = R1_ROOT / "authority-pins.json"
INVENTORY_PATH = R1_ROOT / "fixed-inventory.json"


def loaded() -> tuple[dict, dict]:
    authority = contract.read_json(AUTHORITY_PATH)
    inventory = contract.read_json(INVENTORY_PATH)
    return authority, inventory


def blocked_case(case_id: str, authority: dict, inventory: dict, run_id: str = "test-r1") -> dict:
    path = f"checkpoints/{run_id}--{case_id}.json"
    return contract.make_blocked_case(case_id, inventory, authority, run_id, path)


def write_artifact(root: Path, name: str = "response.bin", content: bytes = b"durable response bytes\n") -> dict:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return {"path": name, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(), "role": "response"}


def measured_negative(root: Path, authority: dict, inventory: dict) -> dict:
    artifact = write_artifact(root)
    case_id = "route-missing_required_asset"
    return {
        "case_id": case_id,
        "run_id": "simulated-r1",
        "checkpoint_path": "checkpoints/simulated-r1--route-missing_required_asset.json",
        "route_kind": "candidate-transport",
        "viewport": {"width": 1440, "height": 1000},
        "candidate_lineage": contract.expected_lineage(inventory, authority),
        "inventory_sha256": contract.R1_FIXED_INVENTORY_SHA256,
        "fixture_manifest_sha256": authority["fixture_manifest_sha256"],
        "observed": {
            "status": "measured",
            "route_scope": "candidate",
            "final_url": "http://127.0.0.1:8878/research.html",
            "transport": "http",
            "secure_context": True,
            "permission_calls": 0,
            "service_workers": "blocked",
            "external_requests": [{"request_index": 0, "url": "http://127.0.0.1:8878/research.html", "resource_kind": "candidate"}],
            "response_evidence": [{"request_index": 0, "evidence_path": artifact["path"], "bytes": artifact["bytes"], "sha256": artifact["sha256"]}],
            "injected_condition": "missing_required_asset",
            "rejection": {"intended": True, "condition": "missing_required_asset", "kind": "required_asset_missing", "distinguishing_evidence": "required asset response was absent from the pinned manifest", "evidence_path": artifact["path"]},
        },
        "evidence": {"simulated_test_only": True, "artifacts": [artifact]},
        "metrics": {"requests": 1, "responses": 1, "decoded_tiles": 0, "rendered_tiles": 0, "error_count": 1, "pending_count": 0, "retries": 0},
        "outcome": "PASS",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


class EvidenceContractR1Tests(unittest.TestCase):
    def test_published_blocked_only_ledger_remains_non_consumable(self):
        authority, inventory = loaded()
        ledger_path = R1_ROOT / "r1-run-p3b-blocked" / "p3b-r1-blocked-01644c.ledger.json"
        resumed = runner.resume_run(ledger_path.parent)
        self.assertEqual(len(resumed["completed"]), 19)
        self.assertEqual(resumed["missing"], [])
        result = contract.validate_ledger(contract.read_json(ledger_path), ledger_path, PACKAGE, inventory, authority)
        self.assertEqual(result["classification"], "complete_blocked_non_consumable")
        self.assertFalse(result["evidence_consumable"])
        self.assertEqual(result["findings"], [])

    def test_competing_create_only_writers_have_one_winner_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as raw:
            target = Path(raw) / "publication.json"
            def publish(value: str):
                try:
                    runner.atomic_create_only(target, {"winner": value})
                    return ("won", value)
                except runner.RunnerError:
                    return ("lost", value)
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(publish, ("writer-a", "writer-b")))
            self.assertEqual(sum(result[0] == "won" for result in results), 1)
            self.assertEqual(sum(result[0] == "lost" for result in results), 1)
            self.assertIn(json.loads(target.read_text())["winner"], {"writer-a", "writer-b"})

    def test_runner_binds_run_inventory_inner_outer_paths_and_rejects_tamper(self):
        authority, inventory = loaded()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            run_root = root / "r1-run-test"
            runner.create_run(run_root, "test-r1", INVENTORY_PATH, AUTHORITY_PATH)
            case_id = sorted(contract.v3.CASE_SPECS)[0]
            runner.record_case(run_root, blocked_case(case_id, authority, inventory))
            checkpoint = run_root / "checkpoints" / f"test-r1--{case_id}.json"
            payload = json.loads(checkpoint.read_text())
            payload["checkpoint_path"] = "checkpoints/other--path.json"
            checkpoint.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(runner.RunnerError):
                runner.resume_run(run_root)

    def test_authority_and_fixed_inventory_are_independent_and_immutable(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            authority_copy = root / "authority.json"
            inventory_copy = root / "inventory.json"
            authority_copy.write_bytes(AUTHORITY_PATH.read_bytes())
            inventory_copy.write_bytes(INVENTORY_PATH.read_bytes())
            authority, findings = contract.validate_authority(authority_copy, inventory_copy)
            self.assertEqual(findings, [])
            inventory_copy.write_bytes(inventory_copy.read_bytes().replace(b"runtime-supplied", b"tampered"))
            _, findings = contract.validate_authority(authority_copy, inventory_copy)
            self.assertTrue(any("fixed inventory" in finding for finding in findings))
            authority_copy.write_text(authority_copy.read_text().replace("01644c62620a08564f1d5ef0bc8b4cea98ce6d25", "wrong"), encoding="utf-8")
            _, findings = contract.validate_authority(authority_copy, INVENTORY_PATH)
            self.assertTrue(findings)

    def test_measured_status_requires_durable_bytes_and_rejects_simulation_by_default(self):
        authority, inventory = loaded()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            case = measured_negative(root, authority, inventory)
            findings = contract.validate_case(case, inventory, authority, root)
            self.assertTrue(any("simulated" in finding for finding in findings))
            self.assertEqual(contract.validate_case(case, inventory, authority, root, allow_simulated=True), [])
            case["evidence"]["artifacts"][0]["sha256"] = "0" * 64
            self.assertTrue(any("digest mismatch" in finding for finding in contract.validate_case(case, inventory, authority, root, allow_simulated=True)))
            case = measured_negative(root, authority, inventory)
            case["evidence"]["artifacts"][0]["path"] = "missing.bin"
            self.assertTrue(any("missing" in finding for finding in contract.validate_case(case, inventory, authority, root, allow_simulated=True)))

    def test_boolean_empty_and_unaccounted_counters_are_rejected(self):
        authority, inventory = loaded()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            case = measured_negative(root, authority, inventory)
            case["metrics"]["requests"] = True
            self.assertTrue(contract.validate_case(case, inventory, authority, root, allow_simulated=True))
            case = measured_negative(root, authority, inventory)
            case["metrics"] = {}
            self.assertTrue(contract.validate_case(case, inventory, authority, root, allow_simulated=True))
            case = measured_negative(root, authority, inventory)
            case["observed"]["external_requests"] = []
            self.assertTrue(contract.validate_case(case, inventory, authority, root, allow_simulated=True))

    def test_generic_negative_rejection_is_not_evidence(self):
        authority, inventory = loaded()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            case = measured_negative(root, authority, inventory)
            case["observed"]["rejection"]["distinguishing_evidence"] = "error"
            self.assertTrue(contract.validate_case(case, inventory, authority, root, allow_simulated=True))
            case = measured_negative(root, authority, inventory)
            case["observed"]["rejection"]["kind"] = "generic_rejection"
            self.assertTrue(contract.validate_case(case, inventory, authority, root, allow_simulated=True))

    def test_r1_runner_refuses_old_or_mismatched_ledger_paths(self):
        authority, inventory = loaded()
        with tempfile.TemporaryDirectory() as raw:
            run_root = Path(raw) / "r1-run-test"
            runner.create_run(run_root, "test-r1", INVENTORY_PATH, AUTHORITY_PATH)
            for case_id in sorted(contract.v3.CASE_SPECS):
                runner.record_case(run_root, blocked_case(case_id, authority, inventory))
            with self.assertRaises(runner.RunnerError):
                runner.finalize_run(run_root, run_root / "old-ledger.json")
            with self.assertRaises(runner.RunnerError):
                runner.finalize_run(run_root, Path(raw) / "test-r1.ledger.json")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-report", type=Path)
    args, _ = parser.parse_known_args()
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if args.json_report:
        report = {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "skips": len(result.skipped), "browser_invoked": False, "runtime_install_attempted": False, "network_contacted": False, "production_changes": False, "synthetic_or_mocked_only": True, "simulated_measured_cases_not_published": True}
        args.json_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
