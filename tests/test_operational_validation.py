import datetime as dt
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("record_operational_validation", ROOT / "scripts/record_operational_validation.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
UTC = dt.timezone.utc


class OperationalValidationTests(unittest.TestCase):
    def manifest(self, published="2026-12-06T12:00:00Z", generated="2026-12-06T11:55:00Z"):
        return {
            "manifest_schema_version": 1,
            "publication_id": "pub-1",
            "published_at": published,
            "datasets": {"data/hazards.json": {"generated_at": generated, "max_age_minutes": 45}},
        }

    def test_nine_hour_gap_is_stale(self):
        now = dt.datetime(2026, 12, 6, 21, 0, tzinfo=UTC)
        result = MOD.evaluate_manifest(self.manifest(), now)
        self.assertEqual(result["status"], "stale")
        self.assertTrue(any("manifest is 540.00 minutes old" in value for value in result["violations"]))

    def test_source_specific_freshness_is_independent(self):
        now = dt.datetime(2026, 12, 6, 12, 10, tzinfo=UTC)
        result = MOD.evaluate_manifest(self.manifest(), now)
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["datasets"]["data/hazards.json"]["age_minutes"], 15.0)

    def test_recovery_event_and_intervals_are_recorded(self):
        now = dt.datetime(2026, 12, 6, 12, 20, tzinfo=UTC)
        previous = {"checked_at": "2026-12-06T12:10:00Z", "status": "stale", "manifest": {"published_at": "2026-12-06T12:00:00Z"}}
        record = MOD.build_record(self.manifest(published="2026-12-06T12:15:00Z"), now, previous)
        self.assertEqual(record["recovery_event"], "delivery recovered after a prior validation violation")
        self.assertEqual(record["check_interval_minutes"], 10.0)
        self.assertEqual(record["publication_interval_minutes"], 15.0)

    def test_invalid_manifest_fails_closed(self):
        result = MOD.evaluate_manifest({}, dt.datetime(2026, 12, 6, 12, 0, tzinfo=UTC))
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(result["violations"])


if __name__ == "__main__":
    unittest.main()
