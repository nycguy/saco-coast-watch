import unittest

from scripts.forecast_verification import peak_metrics, threshold_contingency, verify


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

    def test_threshold_contingency_is_descriptive_and_deterministic(self):
        pairs = [{"forecast_value": 12, "observation_value": 13}, {"forecast_value": 11, "observation_value": 13}, {"forecast_value": 13, "observation_value": 11}]
        result = threshold_contingency(pairs, 12)
        self.assertEqual(result["hits"], 1)
        self.assertEqual(result["false_alarms"], 1)
        self.assertEqual(result["misses"], 1)
        self.assertEqual(result["status"], "descriptive_only")

    def test_peak_metrics_requires_explicit_event_identity(self):
        self.assertEqual(peak_metrics([{"forecast_value": 1, "observation_value": 1}])["status"], "insufficient_sample")
        pairs = [{"event_id": "storm-1", "forecast_value": 2, "observation_value": 1, "valid_at": "2026-12-11T06:00:00Z", "observed_at": "2026-12-11T06:30:00Z"}, {"event_id": "storm-1", "forecast_value": 3, "observation_value": 4, "valid_at": "2026-12-11T07:00:00Z", "observed_at": "2026-12-11T07:00:00Z"}]
        result = peak_metrics(pairs)
        self.assertEqual(result["event_count"], 1)
        self.assertEqual(result["events"][0]["peak_magnitude_error"], -1)


if __name__ == "__main__": unittest.main()
