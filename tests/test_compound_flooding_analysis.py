import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("compound_flooding_analysis", ROOT / "scripts" / "compound_flooding_analysis.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class CompoundFloodingAnalysisTests(unittest.TestCase):
    def coastal(self, count=2):
        return [{"valid_at": f"2026-12-11T{12 + index:02d}:00:00Z", "value": 11 + index * 0.1, "unit": "ft MLLW"} for index in range(count)]

    def river(self, count=2):
        return [{"valid_at": f"2026-12-11T{12 + index:02d}:20:00Z", "value": 1000 + index * 50, "unit": "ft^3/s"} for index in range(count)]

    def test_weak_sample_withholds_association(self):
        result = MOD.analyze(self.coastal(), self.river(), minimum_pairs=3)
        self.assertEqual(result["status"], "insufficient_sample")
        self.assertEqual(result["metrics"], {})
        self.assertIn("withheld", result["reason"])

    def test_compatible_pairs_produce_bounded_metrics(self):
        result = MOD.analyze(self.coastal(10), self.river(10), minimum_pairs=5)
        self.assertEqual(result["status"], "exploratory")
        self.assertEqual(result["pair_count"], 10)
        self.assertIn("pearson_r", result["metrics"])
        self.assertIn("not causation", result["limitation"])
        self.assertEqual(len({row["river_at"] for row in result["pairs"]}), result["pair_count"])

    def test_units_and_time_tolerance_are_fail_closed(self):
        bad_units = [{"valid_at": "2026-12-11T12:00:00Z", "value": 2, "unit": "m"}]
        result = MOD.analyze(self.coastal(1), bad_units, tolerance_minutes=10)
        self.assertEqual(result["pair_count"], 0)
        far = [{"valid_at": "2026-12-11T20:00:00Z", "value": 2, "unit": "ft^3/s"}]
        self.assertEqual(MOD.analyze(self.coastal(1), far, tolerance_minutes=10)["pair_count"], 0)


if __name__ == "__main__":
    unittest.main()
