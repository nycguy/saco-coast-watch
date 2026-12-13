import json
import unittest
from pathlib import Path

from scripts.validate_road_elevation_qc import validate


ROOT = Path(__file__).resolve().parents[1]


class Campaign8RoadElevationConsumerTests(unittest.TestCase):
    def test_compact_consumer_handoff_is_fail_closed_and_complete(self):
        result = validate(ROOT)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["candidate_count"], 145)
        self.assertEqual(result["target_count"], 2)

    def test_target_values_and_interpretation_are_preserved(self):
        qc = json.loads((ROOT / "data/research/gis-005/road-elevation-qc.json").read_text())
        targets = {item["road_name"]: item for item in qc["targets"]}
        self.assertEqual(targets["Eagle Avenue"]["elevation_m_navd88"], 2.680000066757202)
        self.assertEqual(targets["Island View Avenue"]["elevation_m_navd88"], 2.9000000953674316)
        self.assertEqual(targets["Eagle Avenue"]["near_intersection"], "confirmed")
        self.assertEqual(targets["Island View Avenue"]["near_intersection"], "confirmed")
        self.assertFalse(targets["Eagle Avenue"]["pavement_survey"])
        self.assertFalse(targets["Island View Avenue"]["pavement_survey"])

    def test_all_candidates_remain_research_only_terrain_semantics(self):
        qc = json.loads((ROOT / "data/research/gis-005/road-elevation-qc.json").read_text())
        self.assertTrue(qc["semantics"]["terrain_centerline_candidate"]["value"])
        self.assertFalse(qc["semantics"]["pavement_survey"]["value"])
        self.assertEqual(qc["semantics"]["operational_use"], "disabled")
        self.assertEqual(qc["source"]["source_precedence"]["0"], "NoData")
        self.assertIn("bridge", qc["source"]["missing_value_policy"])


if __name__ == "__main__":
    unittest.main()
