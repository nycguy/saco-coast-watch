import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("gis005_build", ROOT / "scripts/build_products.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GIS005ProductsTest(unittest.TestCase):
    def test_package_validates_and_manifest_is_exact(self):
        result = MODULE.build()
        manifest = json.loads((ROOT / "artifact-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(result, manifest)
        self.assertEqual(result["artifact_count"], len(result["artifacts"]))
        self.assertLessEqual(result["largest_artifact_bytes"], 20 * 1024 * 1024)

    def test_scientific_gates_remain_explicit(self):
        audit = json.loads((ROOT / "products/provenance/phase4-coverage-audit.json").read_text())
        gate = audit["release_gate"]
        self.assertTrue(gate["authoritative_water_geometry_passed"])
        self.assertFalse(gate["continuous_local_bathymetry_passed"])
        self.assertFalse(gate["dynamic_model_gate_passed"])

    def test_no_chart_depth_is_promoted_to_terrain(self):
        terrain = json.loads((ROOT / "products/terrain/saco-pilot-01-terrain-1m-metadata.json").read_text())
        chart = json.loads((ROOT / "products/provenance/phase4-source-retrieval.json").read_text())
        self.assertIn("NAVD88", terrain["vertical_reference"])
        self.assertIn("native chart-datum", chart["vertical_datum_policy"])


if __name__ == "__main__":
    unittest.main()
