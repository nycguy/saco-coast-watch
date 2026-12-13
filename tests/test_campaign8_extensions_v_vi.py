import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Campaign8ExtensionVITests(unittest.TestCase):
    def load(self, relative):
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))

    def test_extension_v_corrected_aggregates_and_hashes_are_pinned(self):
        data = self.load("data/research/sci-002-extension-v/consumer.json")
        self.assertEqual(data["source_checkpoint"], "e738631d0578254ab79b61042050bd6723af8bc4")
        self.assertEqual(data["handoff_checkpoint"], "2daf200486ed6dd52ad6907f8de45906d4459d95")
        self.assertEqual(data["aoi_road_scenarios"]["segments"], 76)
        self.assertEqual(data["aoi_road_scenarios"]["named_roads"], 30)
        self.assertEqual(data["aoi_road_scenarios"]["lengths_m"], {"HAT": 3.174, "HAT_plus_1_6": 163.851, "HAT_plus_3_9": 2383.505})
        self.assertTrue(data["datum_and_rights"]["no_transformations"])
        self.assertFalse(data["operational_context"]["production_eligible"])
        for record in data["producer_artifacts"].values():
            self.assertRegex(record["sha256"], r"^[0-9a-f]{64}$")
            self.assertGreater(record["bytes"], 0)

    def test_extension_vi_preserves_native_snapshot_datum_and_unknowns(self):
        data = self.load("data/research/sci-002-extension-vi/consumer.json")
        self.assertEqual(data["source_checkpoint"], "45a5c8ff996d06f0812d30bbb1289a67d60d1dec")
        self.assertEqual(data["handoff_declared_checkpoint"], "2daf200486ed6dd52ad6907f8de45906d4459d95")
        self.assertEqual(data["camp_ellis_snapshot"]["value"], -3.68)
        self.assertEqual(data["camp_ellis_snapshot"]["vertical_reference"], "NAVD88")
        self.assertEqual(data["datum_audit"]["native_wording"], "Mean Low Water")
        self.assertEqual(data["infrastructure_exposure"]["exact_aoi_building_footprints"], 361)
        self.assertEqual(data["infrastructure_exposure"]["tidal_crossing"]["mcp_id"], 297)
        self.assertEqual(data["infrastructure_exposure"]["critical_building_query"]["count"], 0)
        self.assertIn("not proof of absence", data["infrastructure_exposure"]["critical_building_query"]["interpretation"])
        self.assertTrue(all(len(item["sha256"]) == 64 for item in data["producer_artifacts"].values()))
        self.assertIn("HTTP_403_data_release_gate_preserved", data["restrictions"])


if __name__ == "__main__":
    unittest.main()
