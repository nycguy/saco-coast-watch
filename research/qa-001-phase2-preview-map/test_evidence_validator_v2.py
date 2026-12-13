#!/usr/bin/env python3
"""Adversarial deterministic tests for evidence_validator_v2.

No browser, browser download, network route, permission API, or production
service is used here.
"""
from __future__ import annotations

import copy
import io
import json
import argparse
import tempfile
import unittest
from pathlib import Path

import evidence_validator_v2 as validator


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="qa001-validator-")
        root = Path(self.temp.name)
        self.evidence = root / "evidence"
        self.candidate = root / "candidate"
        self.legacy = root / "legacy"
        self.fixtures = root / "fixtures"
        for directory in (self.evidence, self.candidate, self.legacy, self.fixtures):
            directory.mkdir(parents=True)
        (self.evidence / "results").mkdir()
        for relative in validator.REQUIRED_CANDIDATE_ASSETS:
            path = self.candidate / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"synthetic candidate {relative}\n", encoding="utf-8")
        (self.legacy / "index.html").write_text("synthetic legacy\n", encoding="utf-8")
        (self.legacy / "js").mkdir()
        (self.legacy / "js/map.js").write_text("synthetic map\n", encoding="utf-8")
        (self.legacy / "js/vendor").mkdir()
        (self.legacy / "js/vendor/leaflet-1.9.4.js").write_text("synthetic leaflet\n", encoding="utf-8")
        (self.fixtures / "tile.png").write_bytes(b"synthetic-png")
        fixture_manifest = {
            "schema_version": 1,
            "fixture_id": "synthetic-test",
            "rights": "synthetic_only",
            "geographic_inference": False,
            "files": {"tile.png": {"bytes": 13, "sha256": validator.sha256_file(self.fixtures / "tile.png")}},
        }
        (self.fixtures / "fixture-manifest.json").write_text(json.dumps(fixture_manifest, sort_keys=True) + "\n", encoding="utf-8")
        assets = {}
        for relative in validator.REQUIRED_CANDIDATE_ASSETS:
            path = self.candidate / relative
            assets[relative] = {"path": relative, "bytes": path.stat().st_size, "sha256": validator.sha256_file(path)}
        for relative in ("index.html", "js/map.js", "js/vendor/leaflet-1.9.4.js"):
            path = self.legacy / relative
            assets[relative] = {"path": relative, "bytes": path.stat().st_size, "sha256": validator.sha256_file(path)}
        legacy_hash, legacy_count = validator.tree_manifest(self.legacy)
        self.source = {
            "schema_version": 1,
            "candidate": {"candidate_id": validator.CANDIDATE_ID, "source_sha": validator.SOURCE_SHA, "publication_manifest_sha256": validator.sha256_file(self.candidate / "data/publication-manifest.json")},
            "legacy": {"artifact_sha256": legacy_hash, "file_count": legacy_count},
            "assets": assets,
            "fixture_manifest": {"sha256": validator.sha256_file(self.fixtures / "fixture-manifest.json")},
        }
        self.matrix = {"schema_version": 1, "cases": [self.blocked_case(case_id) for case_id in validator.CASE_SPECS]}

    def tearDown(self):
        self.temp.cleanup()

    def blocked_case(self, case_id):
        spec = validator.CASE_SPECS[case_id]
        return {
            "case_id": case_id,
            "source_sha": validator.SOURCE_SHA,
            "candidate_id": validator.CANDIDATE_ID,
            "built_publication_sha256": self.source["candidate"]["publication_manifest_sha256"],
            "fixture_sha256": self.source["fixture_manifest"]["sha256"],
            "route_kind": "local-route-identity" if spec["kind"] == "route" else "legacy-local-synthetic-tile-interception",
            "viewport": copy.deepcopy(spec["viewport"]),
            "expected": {"status": "requires managed browser"},
            "observed": {"status": "not_executed", "blocker": "managed Playwright Chromium unavailable: test interruption"},
            "metrics": {"requested": None, "loaded": None, "error": None, "pending": None},
            "outcome": "BLOCKED",
            "failure_reason": "managed Playwright Chromium unavailable: test interruption",
            "artifact_hashes": {},
            "production_eligible": False,
            "hosted_https_verified": False,
            "physical_device_verified": False,
            "notify004_accepted": False,
            "no_live_delivery": True,
        }

    def validate(self, matrix=None, source=None):
        return validator.validate_bundle(matrix or self.matrix, source or self.source, self.evidence, self.candidate, self.legacy, self.fixtures)

    def test_complete_blocked_ledger_is_valid_but_non_consumable(self):
        result = self.validate()
        self.assertEqual(result["classification"], "all_blocked_ledger_non_consumable")
        self.assertFalse(result["evidence_consumable"])
        self.assertEqual(result["findings"], [])

    def test_one_row_and_fabricated_nine_row_ledgers_are_rejected(self):
        one = {"schema_version": 1, "cases": self.matrix["cases"][:1]}
        nine = {"schema_version": 1, "cases": copy.deepcopy(self.matrix["cases"][:9])}
        for case in nine["cases"]:
            case["outcome"] = "PASS"
            case["observed"] = {}
        self.assertEqual(self.validate(one)["classification"], "invalid")
        self.assertEqual(self.validate(nine)["classification"], "invalid")

    def test_duplicates_extra_and_mixed_status_are_rejected(self):
        duplicate = copy.deepcopy(self.matrix)
        duplicate["cases"].append(copy.deepcopy(duplicate["cases"][0]))
        self.assertEqual(self.validate(duplicate)["classification"], "invalid")
        extra = copy.deepcopy(self.matrix)
        extra["cases"][0]["case_id"] = "map-fabricated-extra-390"
        self.assertEqual(self.validate(extra)["classification"], "invalid")
        mixed = copy.deepcopy(self.matrix)
        mixed["cases"][0]["outcome"] = "UNKNOWN"
        mixed["cases"][0]["observed"] = {"status": "case_error"}
        mixed["cases"][0]["failure_reason"] = "case execution error; preserved unknown"
        self.assertEqual(self.validate(mixed)["classification"], "invalid")

    def test_hash_bytes_and_out_of_root_fail_closed(self):
        tampered = copy.deepcopy(self.source)
        tampered["assets"]["index.html"]["bytes"] += 1
        self.assertEqual(self.validate(source=tampered)["classification"], "invalid")
        outside = copy.deepcopy(self.matrix)
        outside["cases"][0]["artifact_hashes"] = {"../secret": "0" * 64}
        outside["cases"][0]["outcome"] = "PASS"
        outside["cases"][0]["observed"] = {"status": "measured"}
        self.assertEqual(self.validate(outside)["classification"], "invalid")

    def measured_recovery(self, recovered: bool, outcome: str):
        case = self.blocked_case("map-recovery_retry-390")
        case.update({
            "outcome": outcome,
            "failure_reason": None if recovered else "measured recovery defect: fallback remains visible after recovery",
            "artifact_hashes": {"index.html": self.source["assets"]["index.html"]["sha256"]},
            "expected": {"scenario": "recovery_retry"},
            "observed": {
                "status": "measured",
                "initial": {"loaded_count": 1, "fallback_visible": True},
                "tile_counts": {"requested": 5, "loaded": 2, "error": 3, "pending": 0},
                "external_requests_intercepted": [],
                "permission_calls": 0,
                "service_workers": "blocked",
                "secure_context": False,
                "recovery": {"status": "measured", "after_retry": {"loaded_count": 2, "fallback_visible": not recovered}},
            },
            "metrics": {"requested": 5, "loaded": 2, "error": 3, "pending": 0},
        })
        return case

    def test_measured_recovery_pass_and_fail_are_both_explicitly_admissible(self):
        for recovered, outcome in ((True, "PASS"), (False, "FAIL")):
            findings = []
            validator.validate_case(findings, self.measured_recovery(recovered, outcome), validator.CASE_SPECS["map-recovery_retry-390"], self.source, self.evidence, self.candidate, self.legacy)
            self.assertEqual(findings, [])

    def test_unmeasured_recovery_is_unknown_not_a_defect(self):
        case = self.blocked_case("map-recovery_retry-390")
        case.update({"outcome": "UNKNOWN", "failure_reason": "recovery outcome unmeasured; no defect or recovery acceptance may be inferred", "observed": {"status": "unmeasured_recovery"}})
        findings = []
        validator.validate_case(findings, case, validator.CASE_SPECS["map-recovery_retry-390"], self.source, self.evidence, self.candidate, self.legacy)
        self.assertEqual(findings, [])

    def test_forbidden_flags_and_invalid_outcome_are_rejected(self):
        unsafe = copy.deepcopy(self.matrix)
        unsafe["cases"][0]["production_eligible"] = True
        self.assertEqual(self.validate(unsafe)["classification"], "invalid")
        invalid = copy.deepcopy(self.matrix)
        invalid["cases"][0]["outcome"] = "MAYBE"
        self.assertEqual(self.validate(invalid)["classification"], "invalid")

    def test_runner_safeguards_are_static_and_fail_closed(self):
        runner = (Path(__file__).with_name("run_matrix.py")).read_text(encoding="utf-8")
        self.assertIn('service_workers="block"', runner)
        self.assertIn("is_allowed_origin(url, {candidate_url, legacy_url})", runner)
        self.assertIn("is_allowed_origin(request.url, {legacy_url})", runner)
        self.assertIn("return 'denied'", runner)
        self.assertIn('outcome = "UNKNOWN"', runner)
        self.assertIn("case execution error; evidence is unknown", runner)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-report", type=Path)
    args = parser.parse_args()
    if args.json_report:
        stream = io.StringIO()
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ValidatorTests)
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        report = {
            "schema_version": 1,
            "test_id": "qa001-notify004-phase2-evidence-validator-v2-unit",
            "browser_invoked": False,
            "runtime_install_attempted": False,
            "network_contacted": False,
            "tests_run": result.testsRun,
            "failures": [str(item[1]) for item in result.failures],
            "errors": [str(item[1]) for item in result.errors],
            "skipped": [str(item[1]) for item in getattr(result, "skipped", [])],
            "status": "passed" if result.wasSuccessful() else "failed",
            "stdout": stream.getvalue(),
        }
        args.json_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": report["status"], "tests_run": report["tests_run"], "output": str(args.json_report)}, sort_keys=True))
        raise SystemExit(0 if result.wasSuccessful() else 1)
    unittest.main(verbosity=2)
