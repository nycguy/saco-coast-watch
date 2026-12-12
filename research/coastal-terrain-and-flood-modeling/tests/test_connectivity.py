import unittest

import numpy as np

from scripts.connectivity import connected_inundation, disconnected_low_areas, minimax_connection_threshold


class ConnectivityTests(unittest.TestCase):
    def test_connected_inundation_respects_barrier(self):
        elevation = np.array([[0, 0, 0, 0], [0, 2, 2, 0], [0, 0, 0, 0]], dtype=float)
        seed = np.array([[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], dtype=bool)
        connected = connected_inundation(elevation, 1, seed)
        self.assertTrue(connected[0, 3])
        self.assertFalse(connected[1, 1])

    def test_minimax_threshold_finds_saddle(self):
        elevation = np.array([[0, 0, 0], [9, 4, 9], [9, 9, 9]], dtype=float)
        seed = np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=bool)
        threshold = minimax_connection_threshold(elevation, seed)
        self.assertEqual(threshold[1, 1], 4)
        self.assertEqual(threshold[2, 1], 9)

    def test_nodata_and_disconnected_low_area(self):
        elevation = np.array([[0, np.nan, 2], [2, -1, 2], [2, 2, 2]], dtype=float)
        seed = np.array([[1, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=bool)
        connected = connected_inundation(elevation, 0, seed)
        disconnected = disconnected_low_areas(elevation, 0, connected)
        self.assertFalse(disconnected[0, 1])
        self.assertTrue(disconnected[1, 1])


if __name__ == "__main__":
    unittest.main()
