import json
import tempfile
import unittest
from pathlib import Path


class Sci001EvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[3]
        self.evidence = self.root.parent / "sci001-evidence"

    def test_required_raw_bags_and_metadata_exist(self):
        required = [
            self.evidence / "raw/W00449_MB_1m_MLLW_1of1.bag",
            self.evidence / "raw/H12726_MB_4m_MLLW_combined.bag",
            self.evidence / "raw/W00449.xml",
            self.evidence / "raw/H12726.xml",
        ]
        for path in required:
            self.assertTrue(path.is_file(), path)
            self.assertGreater(path.stat().st_size, 0, path)

    def test_audit_rejects_full_domain_claim(self):
        audit = self.root / "research/coastal-bathymetry-datum-resolution/03-COVERAGE-AUDIT.json"
        self.assertTrue(audit.is_file())
        document = json.loads(audit.read_text())
        self.assertEqual(document["qualification"]["continuous_local_bathymetry_gate"], "not_passed")
        self.assertLess(document["coverage_summary"]["union_domain_fraction_approximate"], 0.30)

    def test_native_vertical_references_remain_separate(self):
        report = (self.root / "research/coastal-bathymetry-datum-resolution/04-DATUM-RESOLUTION.md").read_text()
        self.assertIn("No MLLW-to-NAVD88 conversion", report)
        self.assertIn("Camp Ellis sensor zero", report)
        self.assertIn("W00449", report)


if __name__ == "__main__":
    unittest.main()
