import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class HistoricalCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = module("historical_catalog")
        cls.contracts = module("coastal_data_contracts")
        cls.library = json.loads((ROOT / "data/historical-storms.json").read_text(encoding="utf-8"))

    def test_catalog_uses_qualified_rows_and_station_scoped_thresholds(self):
        catalog = self.catalog.build_catalog(self.library)
        self.assertEqual(catalog["source"]["station_id"], "8418150")
        self.assertEqual(catalog["thresholds_ft_mllw"], {"minor": 12.0, "moderate": 13.0, "major": 14.0})
        self.assertGreater(len(catalog["episodes"]), 0)
        self.assertTrue(all(item["quality_state"] == "qualified_observed_samples" for item in catalog["episodes"]))
        self.assertTrue(all(item["peak_ft_mllw"] >= item["threshold_ft_mllw"] for item in catalog["episodes"]))

    def test_threshold_boundary_equality_and_gap_handling(self):
        event = {"id": "fixture", "name": "Fixture", "station": "8418150", "datum": "MLLW", "water_level": [{"observed_at": "2026-01-01T00:00:00Z", "value_ft_mllw": 12.0, "quality": "v"}, {"observed_at": "2026-01-01T00:30:00Z", "value_ft_mllw": 12.2, "quality": "v"}, {"observed_at": "2026-01-01T04:00:00Z", "value_ft_mllw": 12.4, "quality": "v"}]}
        episodes = self.catalog.episodes_for_event(event)
        minor = [item for item in episodes if item["severity"] == "minor"]
        self.assertEqual(len(minor), 2)
        self.assertEqual(minor[0]["sample_count"], 2)
        self.assertIsNone(minor[0]["astronomical_tide_at_peak_ft_mllw"])

    def test_datum_contract_rejects_unlabeled_and_cross_datum_subtraction(self):
        base = {"source_id": "x", "station_id": "x", "observation_time_utc": "2026-01-01T00:00:00Z", "retrieved_at_utc": "2026-01-01T01:00:00Z", "value": 1, "unit": "ft", "quality_state": "qualified", "provenance_ref": "x", "data_role": "measured", "version": 1}
        with self.assertRaisesRegex(self.contracts.ContractError, "vertical reference"):
            self.contracts.require_record({**base, "vertical_reference": "unknown"})
        portland = {**base, "vertical_reference": "MLLW", "station_id": "8418150"}
        camp = {**base, "vertical_reference": "NAVD88-radar-native", "station_id": "432742070225401"}
        with self.assertRaisesRegex(self.contracts.ContractError, "vertical datum mismatch"):
            self.contracts.ensure_portland_camp_ellis_safe(portland, camp)

    def test_statistics_are_descriptive_and_keep_missing_roles(self):
        catalog = self.catalog.build_catalog(self.library)
        stats = self.catalog.build_statistics(self.library, catalog)
        self.assertIn("annual", stats)
        self.assertIn("limitations", stats)
        self.assertTrue(any("trend" in item for item in stats["limitations"]))
        self.assertEqual(stats["source"]["datum"], "MLLW")


if __name__ == "__main__":
    unittest.main()
