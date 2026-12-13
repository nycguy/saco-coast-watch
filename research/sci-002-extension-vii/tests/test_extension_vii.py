import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

import sys

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from event_atlas import fixed_window  # noqa: E402
from aoi_network_sensitivity import components  # noqa: E402


class ExtensionVIIRegressionTests(unittest.TestCase):
    def test_fixed_window_uses_half_open_sample_denominator(self):
        start = dt.datetime(2024, 1, 10)
        end = dt.datetime(2024, 1, 11)
        observed = {
            start + dt.timedelta(minutes=6 * index): (12.1, "0,0,0,0", "v", None)
            for index in range(240)
        }
        result = fixed_window(start, end, observed, {}, [])
        self.assertEqual(result["expected_6min_samples"], 240)
        self.assertEqual(result["quality_valid_rows"], 240)
        self.assertEqual(result["coverage_fraction"], 1.0)

    def test_quality_gap_breaks_duration_runs(self):
        start = dt.datetime(2024, 1, 10)
        observed = {
            start: (12.1, "0,0,0,0", "v", None),
            start + dt.timedelta(minutes=6): (12.1, "0,0,0,0", "v", None),
            start + dt.timedelta(minutes=30): (12.1, "0,0,0,0", "v", None),
        }
        result = fixed_window(start, start + dt.timedelta(hours=1), observed, {}, [])
        self.assertEqual(result["gaps_over_12min_count"], 1)
        self.assertEqual(result["portland_threshold_duration_hours"]["12"][1], 2)

    def test_components_reports_disconnected_graph(self):
        edges = [((0, 0), (1, 0), (1,), 1.0), ((1, 0), (2, 0), (2,), 1.0), ((10, 0), (11, 0), (3,), 1.0)]
        result = components(edges)
        self.assertEqual(result["component_count"], 2)
        self.assertEqual(result["largest_component_nodes"], 3)


if __name__ == "__main__":
    unittest.main()
