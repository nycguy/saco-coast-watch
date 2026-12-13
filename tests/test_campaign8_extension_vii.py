"""Deterministic consumer controls for the qualified SCI-002 Extension VII handoff."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = ROOT / "data/research/sci-002-extension-vii/consumer.json"
RESULTS = CONSUMER.parent / "results"


class Campaign8ExtensionVIITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.consumer = json.loads(CONSUMER.read_text(encoding="utf-8"))

    def test_exact_compact_artifacts_are_hash_bound(self):
        self.assertEqual(self.consumer["source_checkpoint"], "53de6e622415fa63e7f90763d70ce465719b86b5")
        self.assertFalse(self.consumer["production_eligible"])
        for name, record in self.consumer["producer_artifacts"].items():
            path = ROOT / record["path"]
            self.assertTrue(path.is_file(), name)
            self.assertEqual(path.stat().st_size, record["bytes"], name)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record["sha256"], name)

    def test_historical_windows_preserve_station_roles_and_quality(self):
        atlas = self.consumer["historical_atlas"]
        self.assertEqual(atlas["prior_qualified_catalogue"]["portland_threshold_episode_count"], 98)
        self.assertEqual(atlas["prior_qualified_catalogue"]["portland_72h_cluster_count"], 54)
        january = atlas["windows"]["january_10_2024_fixed_window"]
        self.assertEqual(january["portland_peak"]["observed_ft_mllw"], 13.834)
        self.assertEqual(january["portland_peak"]["departure_ft"], 3.95)
        self.assertEqual(january["camp_ellis_native"]["gage_height_ft_native"], 8.53)
        self.assertGreater(january["missing_or_nonqualified_rows"], 0)
        self.assertNotEqual(january["portland_peak"]["observed_ft_mllw"], january["camp_ellis_native"]["gage_height_ft_native"])

    def test_monitoring_network_and_terrain_controls_fail_closed(self):
        monitoring = self.consumer["monitoring"]
        self.assertEqual(monitoring["forecast_pair_qualification"]["eligible_pair_count"], 0)
        self.assertEqual(monitoring["forecast_pair_qualification"]["candidate_pair_count"], 278)
        self.assertEqual(monitoring["ndbc"]["windows"]["january_10_2024"]["significant_wave_height_qc_code_counts"]["3"], 38)
        network = self.consumer["network"]
        self.assertEqual(network["noded_network"]["noded_piece_count"], 238)
        self.assertEqual(network["noded_network"]["noded_node_count"], 224)
        self.assertIn("closure", network["scenario_sensitivity"]["HAT"]["interpretation"])
        terrain = self.consumer["terrain"]
        self.assertIsNone(terrain["source_and_raster_uncertainty"]["minimum_detectable_change_m"])
        self.assertFalse(self.consumer["gate_matrix"]["production_eligible"])

    def test_research_restrictions_are_explicit(self):
        restrictions = " ".join(self.consumer["restrictions"])
        for phrase in ("no datum conversion", "not proof of absence", "excluded from operational alerts"):
            self.assertIn(phrase.lower(), restrictions.lower())


if __name__ == "__main__":
    unittest.main()
