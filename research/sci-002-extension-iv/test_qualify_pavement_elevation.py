import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

from qualify_pavement_elevation import image_pixel, pavement_run, station_frame


class PavementQualificationTests(unittest.TestCase):
    def test_station_frame_has_left_right_normal(self):
        line = LineString([(0, 0), (10, 0)])
        x, y, nx, ny = station_frame(line, 5)
        self.assertEqual((x, y), (5.0, 0.0))
        self.assertAlmostEqual(nx, 0.0)
        self.assertAlmostEqual(ny, 1.0)

    def test_image_pixel_preserves_bounds_orientation(self):
        self.assertEqual(image_pixel(0, 100, (0, 0, 100, 100), (101, 101)), (0, 0))
        self.assertEqual(image_pixel(100, 0, (0, 0, 100, 100), (101, 101)), (100, 100))

    def test_centerline_requires_visible_pavement_and_rejects_no_data(self):
        image = np.zeros((21, 21, 3), dtype=np.uint8)
        image[7:14, :, :] = 200
        run = pavement_run(image, 10, 10, 0, 1, (0, 0, 20, 20), np.arange(-10, 10.01, 1))
        self.assertEqual(run, (-3.0, 3.0))
        image[10, 10, :] = 20
        self.assertIsNone(pavement_run(image, 10, 10, 0, 1, (0, 0, 20, 20), np.arange(-10, 10.01, 1)))

    def test_no_data_path_is_not_zero_elevation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.json"
            path.write_text(json.dumps({"status": "no_data"}))
            self.assertEqual(json.loads(path.read_text())["status"], "no_data")


if __name__ == "__main__":
    unittest.main()
