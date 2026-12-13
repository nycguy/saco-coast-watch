#!/usr/bin/env python3
"""Deterministic adversarial tests for the browser-independent v3 contract."""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import durable_runner_v3 as runner
import evidence_contract_v3 as contract


def inventory() -> dict:
    required = {path: {"bytes": 10, "sha256": "a" * 64, "mime": list(mimes)} for path, mimes in contract.REQUIRED_CANDIDATE_ASSETS.items()}
    return {
        "schema_version": 3,
        "contract_id": contract.CONTRACT_ID,
        "lineage": {"candidate_source_sha": contract.SOURCE_SHA, "candidate_id": contract.CANDIDATE_ID},
        "origins": contract.EXPECTED_ORIGINS,
        "candidate": {"publication_manifest_sha256": "b" * 64, "required_assets": required},
        "fixtures": {"manifest_sha256": "c" * 64},
    }


def blocked_ledger(inv: dict) -> dict:
    return {"schema_version": 3, "contract_id": contract.CONTRACT_ID, "cases": [contract.make_blocked_case(case_id, inv) for case_id in sorted(contract.CASE_SPECS)]}


def measured_base(case_id: str, inv: dict) -> dict:
    spec = contract.CASE_SPECS[case_id]
    return {
        "case_id": case_id,
        "route_kind": spec["route_kind"],
        "viewport": spec["viewport"],
        "candidate_lineage": {"candidate_source_sha": contract.SOURCE_SHA, "candidate_id": contract.CANDIDATE_ID, "publication_manifest_sha256": inv["candidate"]["publication_manifest_sha256"]},
        "fixture_manifest_sha256": inv["fixtures"]["manifest_sha256"],
        "observed": {"status": "measured", "external_requests": [], "permission_calls": 0, "service_workers": "blocked", "secure_context": True, "transport": "http", "final_url": inv["origins"]["candidate"] + "/research.html"},
        "metrics": {"requests": 4, "responses": 4, "decoded_tiles": 4, "rendered_tiles": 4, "error_count": 0, "pending_count": 0, "retries": 0},
        "outcome": "PASS",
        "production_eligible": False,
        "hosted_https_verified": False,
        "physical_device_verified": False,
        "notify004_accepted": False,
        "no_live_delivery": True,
    }


class ContractV3Tests(unittest.TestCase):
    def test_exact_complete_blocked_ledger_is_non_consumable(self):
        inv = inventory()
        result = contract.validate_ledger(blocked_ledger(inv), inv, Path("."))
        self.assertEqual(result["classification"], "complete_blocked_non_consumable")
        self.assertFalse(result["evidence_consumable"])
        self.assertEqual(result["findings"], [])

    def test_partial_and_fabricated_ledgers_are_invalid(self):
        inv = inventory()
        partial = blocked_ledger(inv)
        partial["cases"] = partial["cases"][:1]
        self.assertEqual(contract.validate_ledger(partial, inv, Path("."))["classification"], "invalid")
        fabricated = blocked_ledger(inv)
        fabricated["cases"] = fabricated["cases"][:-1]
        fabricated["cases"].append(copy.deepcopy(fabricated["cases"][0]))
        self.assertEqual(contract.validate_ledger(fabricated, inv, Path("."))["classification"], "invalid")

    def test_lineage_fixture_and_safety_pins_fail_closed(self):
        inv = inventory()
        ledger = blocked_ledger(inv)
        ledger["cases"][0]["candidate_lineage"]["candidate_id"] = "fabricated"
        self.assertEqual(contract.validate_ledger(ledger, inv, Path("."))["classification"], "invalid")
        ledger = blocked_ledger(inv)
        ledger["cases"][0]["fixture_manifest_sha256"] = "wrong"
        self.assertEqual(contract.validate_ledger(ledger, inv, Path("."))["classification"], "invalid")
        ledger = blocked_ledger(inv)
        ledger["cases"][0]["production_eligible"] = True
        self.assertEqual(contract.validate_ledger(ledger, inv, Path("."))["classification"], "invalid")

    def test_negative_pass_requires_the_injected_condition(self):
        inv = inventory()
        case = measured_base("route-missing_required_asset", inv)
        case["observed"].update({"injected_condition": "unrelated_navigation_error", "rejection": {"intended": True, "condition": "unrelated_navigation_error", "distinguishing_evidence": "error"}})
        self.assertTrue(contract.validate_case(case, inv, Path(".")))
        case["observed"]["injected_condition"] = "missing_required_asset"
        case["observed"]["rejection"]["condition"] = "missing_required_asset"
        self.assertEqual(contract.validate_case(case, inv, Path(".")), [])

    def test_metrics_and_map_faults_are_measured_and_consistent(self):
        inv = inventory()
        case = measured_base("map-partial_mixed-390", inv)
        case["observed"].update({"origin": inv["origins"]["legacy"], "path": "/index.html", "transport": "http", "injected_fault": "mixed_success_404", "fallback_visible": True})
        case["metrics"].update({"requests": 4, "responses": 4, "decoded_tiles": 2, "rendered_tiles": 2, "error_count": 2})
        self.assertEqual(contract.validate_case(case, inv, Path(".")), [])
        case["metrics"]["decoded_tiles"] = 5
        self.assertTrue(contract.validate_case(case, inv, Path(".")))

    def test_secure_context_is_observed_not_inferred_as_https(self):
        inv = inventory()
        case = measured_base("map-all_success-390", inv)
        case["observed"].update({"origin": inv["origins"]["legacy"], "path": "/index.html", "injected_fault": "none", "fallback_visible": False})
        self.assertEqual(contract.validate_case(case, inv, Path(".")), [])
        case["observed"]["transport"] = "https"
        self.assertTrue(contract.validate_case(case, inv, Path(".")))

    def test_recovery_verdict_must_match_measurement(self):
        inv = inventory()
        case = measured_base("map-recovery_retry-1440", inv)
        case["observed"].update({"origin": inv["origins"]["legacy"], "path": "/index.html", "injected_fault": "retry_then_recover", "recovery": {"status": "measured", "recovered": False}})
        self.assertTrue(contract.validate_case(case, inv, Path(".")))
        case["outcome"] = "FAIL"
        self.assertEqual(contract.validate_case(case, inv, Path(".")), [])

    def test_inventory_tamper_is_detected(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            candidate = root / "candidate"
            legacy = root / "legacy"
            fixtures = root / "fixtures"
            candidate.mkdir(); legacy.mkdir(); fixtures.mkdir()
            (candidate / "data").mkdir(); (legacy / "js/vendor").mkdir(parents=True)
            for rel in contract.REQUIRED_CANDIDATE_ASSETS:
                path = candidate / rel; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(b"x" * 10)
            (candidate / "data/publication-manifest.json").write_text('{"datasets":{}}', encoding="utf-8")
            (legacy / "index.html").write_bytes(b"legacy")
            (legacy / "js/map.js").write_bytes(b"map")
            (legacy / "js/vendor/leaflet-1.9.4.js").write_bytes(b"leaflet")
            (fixtures / "fixture-manifest.json").write_text('{"fixture_id":"test","files":{}}', encoding="utf-8")
            prior = {"legacy": {"artifact_sha256": contract.tree_manifest(legacy)[0]}, "assets": {}}
            old_fixture_sha, old_legacy_sha = contract.FIXTURE_SHA, contract.LEGACY_TREE_SHA
            contract.FIXTURE_SHA = contract.sha256_file(fixtures / "fixture-manifest.json")
            contract.LEGACY_TREE_SHA = contract.tree_manifest(legacy)[0]
            try:
                inv = contract.build_inventory(candidate, legacy, fixtures, prior)
                self.assertEqual(contract.validate_inventory(inv, candidate, legacy, fixtures), [])
                (candidate / "research.html").write_bytes(b"tampered")
                self.assertTrue(contract.validate_inventory(inv, candidate, legacy, fixtures))
            finally:
                contract.FIXTURE_SHA, contract.LEGACY_TREE_SHA = old_fixture_sha, old_legacy_sha

    def test_runner_is_append_only_and_resumable(self):
        inv = inventory()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw); run_root = root / "run"; ledger_path = root / "ledger.json"
            runner.create_run(run_root, inv, "test-run")
            first = contract.make_blocked_case(sorted(contract.CASE_SPECS)[0], inv)
            runner.record_case(run_root, first)
            state = runner.resume_run(run_root)
            self.assertEqual(len(state["completed"]), 1)
            self.assertEqual(len(state["missing"]), 18)
            with self.assertRaises(runner.RunnerError):
                runner.record_case(run_root, first)
            for case_id in sorted(contract.CASE_SPECS)[1:]:
                runner.record_case(run_root, contract.make_blocked_case(case_id, inv))
            runner.finalize_run(run_root, ledger_path)
            self.assertTrue(ledger_path.is_file())
            with self.assertRaises(runner.RunnerError):
                runner.finalize_run(run_root, ledger_path)

    def test_runner_rejects_tampered_checkpoint_and_wrong_lineage(self):
        inv = inventory()
        with tempfile.TemporaryDirectory() as raw:
            run_root = Path(raw) / "run"
            runner.create_run(run_root, inv, "tamper-run")
            case_id = sorted(contract.CASE_SPECS)[0]
            runner.record_case(run_root, contract.make_blocked_case(case_id, inv))
            checkpoint = run_root / "checkpoints" / f"{case_id}.json"
            payload = json.loads(checkpoint.read_text())
            payload["receipt"]["failure_reason"] = "altered"
            checkpoint.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(runner.RunnerError):
                runner.resume_run(run_root)
            with tempfile.TemporaryDirectory() as raw2:
                other = Path(raw2) / "run"
                runner.create_run(other, inv, "wrong-lineage-run")
                receipt = contract.make_blocked_case(case_id, inv)
                receipt["candidate_lineage"]["candidate_id"] = "wrong"
                with self.assertRaises(runner.RunnerError):
                    runner.record_case(other, receipt)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-report", type=Path)
    args, remaining = parser.parse_known_args()
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if args.json_report:
        report = {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "skips": len(result.skipped), "browser_invoked": False, "runtime_install_attempted": False, "network_contacted": False, "production_changes": False, "synthetic_or_mocked_only": True}
        args.json_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
