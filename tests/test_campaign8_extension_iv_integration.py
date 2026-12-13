import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Campaign8ExtensionIVIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads((ROOT / "data/research/sci-002/sci-002-extension-iv-pavement.json").read_text())

    def test_handoff_and_extension_v_boundary_are_pinned(self):
        handoff = self.document["handoff"]
        self.assertEqual(handoff["checkpoint"], "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40")
        self.assertEqual(handoff["extension_v"]["status"], "not_published_on_verified_science_branch")
        self.assertFalse(self.document["production_eligible"])

    def test_access_and_interior_windows_are_distinct(self):
        self.assertEqual(self.document["windows"]["access"], "0-15 m from the Seaside Avenue endpoint")
        self.assertEqual(self.document["windows"]["interior"], "20 m from the endpoint through 10 m before the endpoint")
        self.assertTrue(self.document["windows"]["comparison_rule"].startswith("Access and interior windows are distinct"))
        self.assertTrue(self.document["interpretation"]["not_a_pavement_survey"])

    def test_values_counts_and_operational_fail_closed_controls(self):
        eagle = self.document["roads"]["Eagle Avenue"]
        island = self.document["roads"]["Island View Avenue"]
        self.assertEqual(eagle["access_0_15m"]["class_2_ground_count"], 64)
        self.assertEqual(island["access_0_15m"]["class_2_ground_count"], 74)
        self.assertAlmostEqual(eagle["existing_composite_candidate_m_navd88"], 2.680000066757202)
        self.assertAlmostEqual(island["existing_composite_candidate_m_navd88"], 2.9000000953674316)
        self.assertTrue(all(value is False for value in self.document["operational_controls"].values()))


if __name__ == "__main__":
    unittest.main()
