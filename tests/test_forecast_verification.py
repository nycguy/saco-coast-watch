import unittest

from scripts.forecast_verification import verify


class ForecastVerificationTests(unittest.TestCase):
    def setUp(self):
        self.run = {"product_id": "nws", "run_id": "nws:1", "capture_kind": "realtime", "issued_at": "2026-12-11T00:00:00Z", "geographic_id": "portland", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "source_identity": "NWS|https://example.gov/forecast", "station_identity": "portland-grid", "points": [{"valid_at": "2026-12-11T06:00:00Z", "value": 12.0}, {"valid_at": "2026-12-11T12:00:00Z", "value": 13.0}]}
        self.observations = [{"station_id": "8418150", "source_identity": "NOAA CO-OPS|8418150", "geographic_id": "portland", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2026-12-11T06:00:00Z", "value": 11.5, "quality_status": "verified"}, {"station_id": "8418150", "source_identity": "NOAA CO-OPS|8418150", "geographic_id": "portland", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2026-12-11T12:00:00Z", "value": 12.5, "quality_status": "verified"}]

    def test_matches_compatible_pairs_and_reports_weak_sample(self):
        result = verify([self.run], self.observations, minimum_independent_days=30)
        self.assertEqual(result["coverage"]["matched_pair_count"], 2)
        self.assertEqual(result["metrics"]["overall"]["mae"], 0.5)
        self.assertEqual(result["display_status"], "insufficient_sample")

    def test_datum_and_geography_mismatches_are_not_matched(self):
        bad = [{**self.observations[0], "vertical_datum": "NAVD88"}, {**self.observations[1], "geographic_id": "camp-ellis"}]
        result = verify([self.run], bad)
        self.assertEqual(result["coverage"]["matched_pair_count"], 0)
        self.assertEqual(result["status"], "collecting")

    def test_non_realtime_runs_are_excluded(self):
        result = verify([{**self.run, "capture_kind": "retrospective_archive"}], self.observations)
        self.assertEqual(result["coverage"]["eligible_run_count"], 0)
        self.assertIn("run_not_operationally_eligible", result["coverage"]["rejection_counts"])

    def test_missing_source_or_station_identity_is_not_matched(self):
        result = verify([{**self.run, "source_identity": None}], self.observations)
        self.assertEqual(result["coverage"]["matched_pair_count"], 0)
        self.assertIn("forecast_source_identity_missing", result["coverage"]["rejection_counts"])
        result = verify([self.run], [{**self.observations[0], "station_id": ""}])
        self.assertEqual(result["coverage"]["matched_pair_count"], 0)
        self.assertIn("observation_station_identity_missing", result["coverage"]["rejection_counts"])

    def test_observation_inside_native_interval_is_matched(self):
        run = {**self.run, "points": [{"valid_at": "2026-12-11T06:00:00Z", "valid_end": "2026-12-11T08:00:00Z", "value": 12.0}]}
        observation = [{**self.observations[0], "observed_at": "2026-12-11T07:30:00Z"}]
        result = verify([run], observation)
        self.assertEqual(result["coverage"]["matched_pair_count"], 1)
        self.assertEqual(result["pairs"][0]["valid_end"], "2026-12-11T08:00:00Z")

    def test_event_peak_threshold_and_uncertainty_are_descriptive(self):
        result = verify([self.run], self.observations, minimum_independent_days=30, threshold=12.5)
        event = result["metrics"]["event"]
        self.assertEqual(event["event_count"], 1)
        self.assertEqual(event["peak_magnitude_mae"], 0.5)
        self.assertEqual(event["contingency"], {"threshold": 12.5, "hits": 1, "false_alarms": 0, "misses": 0, "correct_negatives": 1})
        self.assertIsNotNone(result["metrics"]["uncertainty"]["mean_error_95ci"])
        self.assertEqual(result["metrics"]["uncertainty"]["status"], "insufficient_sample")


if __name__ == "__main__": unittest.main()
