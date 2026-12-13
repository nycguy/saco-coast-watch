import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "scripts" / "s3_terrain_road_audit.py"
SPEC = importlib.util.spec_from_file_location("s3_terrain_road_audit", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class S3TerrainRoadAuditTests(unittest.TestCase):
    def test_target_minimums_are_reported_in_metres_and_feet(self):
        rows = [
            {"road_name": "Eagle Avenue", "sample_count": "2", "valid_sample_count": "2",
             "length_m_inside_primary_aoi": "10", "minimum_elevation_m_navd88": "2.68",
             "maximum_elevation_m_navd88": "3.0"},
        ]
        result = MODULE.summarize(rows, "Eagle Avenue")
        self.assertAlmostEqual(result["minimum_centerline_terrain_m_navd88"], 2.68)
        self.assertAlmostEqual(result["minimum_centerline_terrain_ft_navd88"], 8.7926509, places=5)

    def test_missing_target_fails_loudly(self):
        with self.assertRaises(ValueError):
            MODULE.summarize([], "Island View Avenue")


if __name__ == "__main__":
    unittest.main()
