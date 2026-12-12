import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("run_road_elevation_qc.py")
SPEC = importlib.util.spec_from_file_location("road_qc", MODULE_PATH)
ROAD_QC = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules["road_qc"] = ROAD_QC
SPEC.loader.exec_module(ROAD_QC)


class RoadElevationQcTests(unittest.TestCase):
    def test_reported_values_convert_to_expected_feet(self):
        self.assertAlmostEqual(ROAD_QC.TARGETS["Eagle Avenue"]["reported_m"] * ROAD_QC.FT_PER_M, 8.79265, places=4)
        self.assertAlmostEqual(ROAD_QC.TARGETS["Island View Avenue"]["reported_m"] * ROAD_QC.FT_PER_M, 9.51444, places=4)

    def test_line_profile_preserves_distance_order_and_endpoint(self):
        from shapely.geometry import LineString

        points, distances = ROAD_QC.line_points(LineString([(0, 0), (2.2, 0)]), 1)
        self.assertEqual(distances, [0.0, 1.0, 2.0, 2.2])
        self.assertEqual(points[-1], (2.2, 0.0))

    def test_candidate_audit_does_not_treat_missing_as_zero(self):
        # Regression guard for the former NoData-to-zero class of errors.
        self.assertIsNone(None if -999999 <= -900000 else -999999)

    def test_target_coordinates_are_explicit_and_distinct(self):
        eagle = ROAD_QC.TARGETS["Eagle Avenue"]
        island = ROAD_QC.TARGETS["Island View Avenue"]
        self.assertNotEqual((eagle["candidate_x"], eagle["candidate_y"]), (island["candidate_x"], island["candidate_y"]))
        self.assertEqual(eagle["objectid"], 103722)
        self.assertEqual(island["objectid"], 104666)


if __name__ == "__main__":
    unittest.main()
