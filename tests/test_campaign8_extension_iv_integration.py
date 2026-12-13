import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Campaign8ExtensionIVIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads((ROOT / "data/research/sci-002-extension-iv/pavement-ground-consumer.json").read_text())

    def test_handoff_and_extension_v_boundary_are_pinned(self):
        handoff = self.document["handoff"]
        self.assertEqual(handoff["checkpoint"], "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40")
        self.assertEqual(self.document["operational_use"], "disabled")

    def test_access_and_interior_windows_are_distinct(self):
        self.assertEqual(self.document["roads"]["Eagle Avenue"]["windows"]["access_0_15m"]["point_count"], 64)
        self.assertEqual(self.document["roads"]["Eagle Avenue"]["windows"]["interior_20m_to_end_minus_10m"]["point_count"], 1848)
        self.assertTrue(self.document["roads"]["Eagle Avenue"]["pavement_survey"] is False)
        self.assertIn("0-15 m access window", " ".join(self.document["interpretation_controls"]))

    def test_values_counts_and_operational_fail_closed_controls(self):
        eagle = self.document["roads"]["Eagle Avenue"]
        island = self.document["roads"]["Island View Avenue"]
        self.assertEqual(eagle["windows"]["access_0_15m"]["point_count"], 64)
        self.assertEqual(island["windows"]["access_0_15m"]["point_count"], 74)
        self.assertAlmostEqual(eagle["terrain_centerline_candidate_m_navd88"], 2.680000066757202)
        self.assertAlmostEqual(island["terrain_centerline_candidate_m_navd88"], 2.9000000953674316)
        self.assertEqual(self.document["operational_use"], "disabled")


if __name__ == "__main__":
    unittest.main()
