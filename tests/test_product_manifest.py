import copy
import json
import unittest
from pathlib import Path

from scripts.validate_product_manifest import validate_manifest


ROOT = Path(__file__).resolve().parents[1]


class ProductManifestTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / "data/products/v1.json").read_text(encoding="utf-8"))

    def test_development_manifest_registers_two_isolated_products(self):
        result = validate_manifest(self.document)
        self.assertEqual(result["product_ids"], ["sacocast", "coastal-intelligence-platform"])
        self.assertEqual(self.document["status"], "development-only")
        self.assertEqual(self.document["products"][1]["release_boundary"], "no-production-target")

    def test_duplicate_ids_are_rejected(self):
        invalid = copy.deepcopy(self.document)
        invalid["products"][1]["id"] = "sacocast"
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_manifest(invalid)

    def test_conflicting_name_and_production_target_are_rejected(self):
        invalid = copy.deepcopy(self.document)
        invalid["products"][1]["display_name"] = "ShoreCast"
        with self.assertRaisesRegex(ValueError, "reserved"):
            validate_manifest(invalid)
        invalid = copy.deepcopy(self.document)
        invalid["products"][1]["release_boundary"] = "existing-production-guarded-workflow"
        with self.assertRaisesRegex(ValueError, "production target"):
            validate_manifest(invalid)


if __name__ == "__main__":
    unittest.main()
