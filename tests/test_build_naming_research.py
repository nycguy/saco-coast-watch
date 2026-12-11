import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("naming", ROOT / "scripts/build_naming_research.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class NamingResearchTests(unittest.TestCase):
    def test_offline_build_is_ranked_bounded_and_excludes_requested_names(self):
        with tempfile.TemporaryDirectory() as directory:
            result = MOD.build(Path(directory) / "names.json", offline=True)
        self.assertEqual([item["rank"] for item in result["ranked_shortlist"]], [1, 2, 3, 4, 5])
        self.assertEqual({item["name"] for item in result["excluded_names"]}, {"CoastIQ", "ShoreCast"})
        self.assertTrue(any("trademark" in limitation for limitation in result["limitations"]))

    def test_online_shape_keeps_exact_matches_separate_from_search_results(self):
        with tempfile.TemporaryDirectory() as directory:
            result = MOD.build(Path(directory) / "names.json", offline=True)
        self.assertTrue(all("exact_repository_matches" in check and "top_public_results" in check for check in result["public_checks"]))


if __name__ == "__main__":
    unittest.main()
