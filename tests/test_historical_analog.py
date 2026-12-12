import unittest

from scripts.historical_analog import rank_analogs


class HistoricalAnalogTests(unittest.TestCase):
    def test_ranks_by_explicit_scaled_distance_and_preserves_feature_detail(self):
        target = {"portland_peak_ft_mllw": 13.8, "significant_wave_height_m": 7.0}
        events = [
            {"event_id": "far", "portland_peak_ft_mllw": 12.0, "significant_wave_height_m": 2.0},
            {"event_id": "near", "portland_peak_ft_mllw": 13.7, "significant_wave_height_m": 6.8},
        ]
        result = rank_analogs(target, events, {"portland_peak_ft_mllw": 1.0, "significant_wave_height_m": 1.0})
        self.assertEqual([item["event_id"] for item in result], ["near", "far"])
        self.assertEqual(result[0]["comparable_feature_count"], 2)
        self.assertAlmostEqual(result[0]["feature_distances"]["portland_peak_ft_mllw"], 0.1)

    def test_missing_features_are_not_imputed(self):
        result = rank_analogs({"a": 1, "b": 2}, [{"event_id": "one", "a": 1}], {"a": 1, "b": 1})
        self.assertEqual(result[0]["comparable_feature_count"], 1)

    def test_rejects_nonpositive_scale(self):
        with self.assertRaises(ValueError):
            rank_analogs({"a": 1}, [{"event_id": "one", "a": 1}], {"a": 0})

