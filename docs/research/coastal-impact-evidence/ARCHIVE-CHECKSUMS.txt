import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "validate_impact_evidence.py"
SPEC = importlib.util.spec_from_file_location("validate_impact_evidence", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ImpactEvidenceTests(unittest.TestCase):
    def test_impact_library_is_valid(self):
        self.assertEqual(MODULE.validate(), [])


    def test_all_records_have_explicit_uncertainty_and_location_precision(self):
        records = MODULE.load("evidence-records.json")["records"]
        self.assertTrue(all(record["uncertainty"] and record["location_precision"] for record in records))


    def test_private_archive_limit_is_at_most_20_mib(self):
        manifest = MODULE.load("evidence-manifest.json")
        self.assertLessEqual(manifest["private_archive"]["chunk_limit_bytes"], 20 * 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
