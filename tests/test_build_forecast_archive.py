import copy
import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_forecast_archive", ROOT / "scripts" / "build_forecast_archive.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
NOW = dt.datetime(2026, 12, 11, 12, tzinfo=dt.timezone.utc)


def run(run_id="run-a", kind="realtime", issued="2026-12-11T00:00:00Z", captured="2026-12-11T00:05:00Z"):
    return {
        "schema_version": 1, "run_id": run_id, "product_id": "NWS-GYX-RR9", "geographic_id": "CAMP_ELLIS_SPLASHOVER", "nominal_cycle_at": None, "issued_at": issued, "first_captured_at": captured, "publication_at": "2026-12-11T00:06:00Z", "capture_kind": kind, "unit": "ft", "vertical_datum": "MLLW", "model_station_coordinates": None, "geographic_match_evidence": "Exact official RR9 site block; no inferred footprint", "source_url": "https://forecast.weather.gov/product.php?issuedby=GYX&product=RR9&site=GYX", "raw_sha256": "a" * 64, "variable": "total_water_level", "points": [{"valid_at": "2026-12-11T01:00:00Z", "value": 11.2, "quality_flags": []}, {"valid_at": "2026-12-11T02:00:00Z", "value": 11.5, "quality_flags": []}],
    }


class ForecastArchiveTests(unittest.TestCase):
    def test_valid_run_preserves_identity_and_is_operationally_eligible(self):
        result = MOD.validate_run(run(), NOW)
        self.assertEqual(result["status"], "valid")
        self.assertTrue(result["operational_eligible"])
        self.assertEqual(result["first_valid_at"], "2026-12-11T01:00:00Z")
        self.assertNotIn("accuracy", result)

    def test_missing_issuance_and_bad_identity_are_invalid(self):
        missing = run(); missing["issued_at"] = None
        bad = run(); bad["vertical_datum"] = ""
        self.assertIn("issuance", MOD.validate_run(missing, NOW)["reason"])
        self.assertEqual(MOD.validate_run(bad, NOW)["status"], "invalid")

    def test_duplicate_points_and_duplicate_runs_are_not_silently_counted(self):
        duplicate_point = run(); duplicate_point["points"].append(copy.deepcopy(duplicate_point["points"][0]))
        self.assertIn("duplicate valid timestamp", MOD.validate_run(duplicate_point, NOW)["reason"])
        health = MOD.archive_health([run(), run()], NOW)
        self.assertEqual(health["duplicate_count"], 1)
        self.assertEqual(health["run_count"], 1)

    def test_retroactive_and_late_captures_are_retained_but_ineligible(self):
        retrospective = MOD.validate_run(run(kind="retrospective_archive"), NOW)
        late_run = run(captured="2026-12-11T01:30:00Z")
        late_run["publication_at"] = "2026-12-11T01:31:00Z"
        late = MOD.validate_run(late_run, NOW)
        self.assertFalse(retrospective["operational_eligible"])
        self.assertIn("retrospective", retrospective["eligibility_reasons"][0])
        self.assertFalse(late["operational_eligible"])
        self.assertTrue(late["late"])

    def test_points_before_issuance_are_retained_but_ineligible(self):
        preissuance = run()
        preissuance["points"][0]["valid_at"] = "2026-12-10T23:00:00Z"
        result = MOD.validate_run(preissuance, NOW)
        self.assertEqual(result["preissuance_point_count"], 1)
        self.assertFalse(result["operational_eligible"])

    def test_preissuance_point_cannot_become_eligible_when_later_points_are_timely(self):
        run_value = run()
        run_value["first_captured_at"] = "2026-12-10T22:30:00Z"
        run_value["points"] = [{"valid_at": "2026-12-10T23:00:00Z", "value": 11.0, "quality_flags": []}, {"valid_at": "2026-12-11T02:00:00Z", "value": 11.5, "quality_flags": []}]
        result = MOD.validate_run(run_value, NOW)
        self.assertEqual(result["preissuance_point_count"], 1)
        self.assertFalse(result["late"])
        self.assertFalse(result["operational_eligible"])
        self.assertIn("before issuance", " ".join(result["eligibility_reasons"]))

    def test_invalid_horizon_and_missing_points_fail_closed(self):
        old = run(issued="2026-12-11T03:00:00Z")
        self.assertIn("precede issuance", MOD.validate_run(old, NOW)["reason"])
        no_points = run(); no_points["points"] = []
        self.assertIn("points", MOD.validate_run(no_points, NOW)["reason"])

    def test_future_issuance_and_capture_fail_closed(self):
        future_issue = run(issued="2026-12-11T13:00:00Z", captured="2026-12-11T13:01:00Z")
        future_capture = run(captured="2026-12-11T13:00:00Z")
        self.assertIn("future", MOD.validate_run(future_issue, NOW)["reason"])
        self.assertIn("future", MOD.validate_run(future_capture, NOW)["reason"])

    def test_retention_is_reported_without_deleting_history(self):
        old = run(issued="2026-08-01T00:00:00Z", captured="2026-08-01T00:05:00Z")
        health = MOD.archive_health([old], NOW, max_age_days=90)
        self.assertEqual(health["run_count"], 1)
        self.assertEqual(health["runs"][0]["retention_status"], "outside_rolling_window")

    def test_archive_health_enforces_byte_budget_and_reports_no_accuracy(self):
        health = MOD.archive_health([run(), run("run-b")], NOW, max_bytes=10)
        self.assertTrue(health["over_byte_budget"])
        self.assertEqual(health["archive_mode"], "health_only_no_accuracy_claim")
        self.assertNotIn('"accuracy":', json.dumps(health).lower())

    def test_missing_and_malformed_archive_are_unavailable(self):
        missing = MOD.load(Path("/not/a/forecast-archive.json"), NOW)
        self.assertEqual(missing["status"], "unavailable")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "archive.json"; path.write_text("{bad", encoding="utf-8")
            malformed = MOD.load(path, NOW)
        self.assertEqual(malformed["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
