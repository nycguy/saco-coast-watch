import unittest

from shapely.geometry import LineString

from scripts.road_elevation_profiles import local_minima, sample_line


class RoadProfileTests(unittest.TestCase):
    def test_sample_line_has_endpoints(self):
        points = sample_line(LineString([(0, 0), (25, 0)]), interval=10)
        self.assertEqual(points[0], (0.0, 0.0))
        self.assertEqual(points[-1], (25.0, 0.0))
        self.assertGreaterEqual(len(points), 3)

    def test_local_minimum_detection_ignores_missing_values(self):
        values = [3.0, 2.0, 1.0, 2.0, None, 4.0]
        self.assertEqual(local_minima(values, neighborhood=1), [2])


if __name__ == "__main__":
    unittest.main()
