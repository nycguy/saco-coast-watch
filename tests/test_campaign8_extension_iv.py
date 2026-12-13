import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.validate_sci002_extension_iv import CONTRACT_PATH, validate


ROOT = Path(__file__).resolve().parents[1]


class Campaign8ExtensionIVTests(unittest.TestCase):
    def test_qualified_handoff_contract_is_research_only(self):
        result = validate(ROOT)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["handoff_checkpoint"], "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40")
        self.assertEqual(result["road_count"], 2)
        self.assertEqual(result["profile_row_count"], 111)

    def test_access_and_interior_distributions_and_station_accounting(self):
        contract = json.loads((ROOT / CONTRACT_PATH).read_text(encoding="utf-8"))
        eagle = contract["roads"]["Eagle Avenue"]
        island = contract["roads"]["Island View Avenue"]
        self.assertEqual(eagle["orthophoto_stations"]["supported"] + eagle["orthophoto_stations"]["ambiguous_or_not_visible"], 57)
        self.assertEqual(island["orthophoto_stations"]["supported"] + island["orthophoto_stations"]["ambiguous_or_not_visible"], 54)
        self.assertEqual(eagle["windows"]["access_0_15m"]["point_count"], 64)
        self.assertEqual(eagle["windows"]["interior_20m_to_end_minus_10m"]["point_count"], 1848)
        self.assertLess(eagle["windows"]["access_0_15m"]["median_m"], eagle["windows"]["interior_20m_to_end_minus_10m"]["median_m"])
        self.assertLess(island["windows"]["access_0_15m"]["median_m"], island["windows"]["interior_20m_to_end_minus_10m"]["median_m"])

    def test_vertical_and_operational_controls_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            contract_path = root / CONTRACT_PATH
            contract_path.parent.mkdir(parents=True)
            contract = json.loads((ROOT / CONTRACT_PATH).read_text(encoding="utf-8"))
            contract["operational_use"] = "enabled"
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            with self.assertRaises(ValueError):
                validate(root)

            shutil.copy2(ROOT / CONTRACT_PATH, contract_path)
            contract = json.loads(contract_path.read_text(encoding="utf-8"))
            contract["provenance"]["vertical_reference_limitation"] = "unknown"
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            with self.assertRaises(ValueError):
                validate(root)

    def test_handoff_output_hashes_are_pinned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            contract_path = root / CONTRACT_PATH
            contract_path.parent.mkdir(parents=True)
            contract = json.loads((ROOT / CONTRACT_PATH).read_text(encoding="utf-8"))
            contract["rights_and_bytes"]["source_output_sha256"]["pavement_profile"] = "0" * 64
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            with self.assertRaises(ValueError):
                validate(root)

    def test_scenarios_are_context_not_cross_product_validation(self):
        contract = json.loads((ROOT / CONTRACT_PATH).read_text(encoding="utf-8"))
        comparison = contract["municipal_comparison"]
        self.assertEqual(set(comparison["public_geometry_layers"]), {"HAT", "HAT_plus_1_6_feet", "HAT_plus_3_9_feet"})
        self.assertEqual(set(comparison["city_plan_reported_roadway_lengths_ft"]), {"one_percent_storm_surge_plus_1_6_ft", "one_percent_storm_surge_plus_3_0_ft"})
        self.assertIn("distinct products", comparison["scenario_control"])
        self.assertTrue(comparison["not_a_pavement_or_flood_claim"])


if __name__ == "__main__":
    unittest.main()
