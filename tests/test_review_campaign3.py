import importlib.util
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("review", ROOT / "scripts/review_campaign3.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class Campaign3ReviewTests(unittest.TestCase):
    def test_independent_review_passes_without_release_targets(self):
        result = MOD.review()
        self.assertEqual(result["overall"], "passed")
        self.assertGreaterEqual(len(result["checks"]), 6)
        self.assertTrue(all(item["status"] == "passed" for item in result["checks"]))


if __name__ == "__main__":
    unittest.main()
