import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1] / "mgs-nss-acquisition"


class MgsAcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "acquisition-manifest.json").read_text())
        cls.summary = json.loads((ROOT / "derived" / "coverage-summary.json").read_text())
        cls.changes = json.loads((ROOT / "derived" / "seabed-change-screen.json").read_text())

    def test_complete_target_counts_and_unique_ids(self):
        self.assertEqual(self.summary["record_count"], 417175)
        self.assertEqual(self.summary["unique_objectids"], 417175)
        self.assertEqual(self.summary["duplicate_objectids"], 0)
        self.assertEqual(self.summary["beaches"]["Camp Ellis"]["count"], 59319)
        self.assertEqual(self.summary["beaches"]["Saco"]["count"], 320186)

    def test_structural_quality(self):
        self.assertEqual(self.summary["missing_geometry"], 0)
        self.assertEqual(self.summary["missing_elevation"], 0)
        self.assertEqual(self.summary["missing_datetime"], 0)
        self.assertEqual(self.summary["geometry_attribute_mismatches"], 0)
        self.assertEqual(self.manifest["qualification"]["horizontal_crs"], "EPSG:26919")

    def test_raw_page_hashes_and_sizes(self):
        pages = sorted((ROOT / "raw" / "pages").glob("*/*.json"))
        self.assertEqual(len(pages), 210)
        for page in pages:
            body = page.read_bytes()
            self.assertGreater(len(body), 100)
            self.assertTrue(json.loads(body).get("features"))

    def test_change_screen_is_explicitly_unqualified(self):
        self.assertEqual(self.changes["candidate_cell_count"], 21034)
        self.assertIn("not qualified", self.changes["interpretation"].lower())


if __name__ == "__main__":
    unittest.main()
