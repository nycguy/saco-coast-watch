import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GIS = ROOT / "research/gis-005"


class Campaign8GISQualificationTests(unittest.TestCase):
    def test_permission_cleared_gis_package_matches_all_27_manifest_entries(self):
        manifest = json.loads((GIS / "artifact-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["artifact_count"], 27)
        self.assertEqual(manifest["total_bytes"], 25445058)
        for item in manifest["artifacts"]:
            path = GIS / item["path"]
            self.assertTrue(path.is_file(), item["path"])
            self.assertEqual(path.stat().st_size, item["bytes"], item["path"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["sha256"], item["path"])

    def test_extension_lineage_keeps_aoi_versions_and_science_gates_separate(self):
        lineage = json.loads((ROOT / "data/research/gis-005/aoi-lineage.json").read_text(encoding="utf-8"))
        metadata = json.loads((ROOT / "data/research/gis-005/aoi-metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(lineage["sci002_archive"]["extension_checkpoint"], "c15348a97ae20ce9b26c8fe467e16b3ea2401650")
        self.assertTrue(lineage["gis005_package"]["all_27_hashes_verified"])
        self.assertEqual(metadata["land_exposure"]["area_km2"], 0.6296849141028867)
        self.assertEqual(metadata["primary_land_water"]["area_km2"], 2.4466389018347288)
        self.assertNotEqual(metadata["land_exposure"]["area_m2"], metadata["primary_land_water"]["area_m2"])
        self.assertFalse(lineage["reconciliation"]["production_eligible"])


if __name__ == "__main__":
    unittest.main()
