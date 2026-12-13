import json
import unittest
from pathlib import Path

from scripts.validate_island_view_street_identity import validate


ROOT = Path(__file__).resolve().parents[1]


class Campaign8IslandViewStreetIdentityTests(unittest.TestCase):
    def test_immutable_compact_consumer_and_assets_are_exact(self):
        result = validate(ROOT)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["profile_rows"], 115)
        self.assertEqual(result["files"], 5)

    def test_identity_roles_distances_and_research_gates_are_preserved(self):
        consumer = json.loads((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
        self.assertEqual(consumer["source_commit"], "9cf8348035369f4a9499f7f269b07186f9601614")
        self.assertEqual(consumer["road"]["e911_objectid"], 103539)
        self.assertEqual(consumer["road"]["crs"], "EPSG:26919")
        self.assertFalse(consumer["production_eligible"])
        self.assertEqual(consumer["operational_use"], "disabled")
        self.assertAlmostEqual(consumer["verified_measurements"]["native_raster_minimum_m_navd88"], 3.539999962, places=6)
        self.assertAlmostEqual(consumer["verified_measurements"]["published_derivative_m_navd88"], 3.710000038, places=6)
        self.assertAlmostEqual(consumer["recomputed_distances_m"]["cell_center_to_published_point"], 107.170041674, places=3)
        self.assertAlmostEqual(consumer["recomputed_distances_m"]["centerline_sample_to_published_point"], 107.228342337, places=3)

    def test_prior_avenue_and_eagle_values_remain_unchanged(self):
        qc = json.loads((ROOT / "data/research/gis-005/road-elevation-qc.json").read_text())
        targets = {item["road_name"]: item for item in qc["targets"]}
        self.assertEqual(targets["Eagle Avenue"]["elevation_m_navd88"], 2.680000066757202)
        self.assertEqual(targets["Island View Avenue"]["elevation_m_navd88"], 2.9000000953674316)


if __name__ == "__main__":
    unittest.main()
