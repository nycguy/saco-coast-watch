import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("impact_validator", ROOT / "scripts/validate_impact_evidence.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ImpactEvidenceTests(unittest.TestCase):
    def test_library_is_valid(self):
        self.assertEqual(MODULE.validate(), [])

    def test_portland_and_camp_ellis_are_not_cross_datum(self):
        import json

        library = json.loads((ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json").read_text())
        camp = next(item for item in library["evidence"] if item["evidence_id"] == "E-2024-01-13-CAMP-ELLIS-001")
        portland = next(item for item in library["evidence"] if item["evidence_id"] == "E-2024-01-13-PORTLAND-001")
        self.assertNotEqual(camp["impact"]["measurement"]["datum"], portland["impact"]["measurement"]["datum"])
        self.assertIn("must not be converted", " ".join(camp["limitations"]))

    def test_road_records_do_not_claim_coordinates_or_depth(self):
        import json

        library = json.loads((ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json").read_text())
        roads = [item for item in library["evidence"] if item["claim_type"] == "road_closure"]
        self.assertGreaterEqual(len(roads), 4)
        self.assertTrue(all(item["location"]["latitude"] is None for item in roads if item["location"]["location_precision"] == "road_corridor"))
        self.assertTrue(all("depth" in " ".join(item["limitations"]).lower() or "inundation survey" in " ".join(item["limitations"]).lower() for item in roads))


if __name__ == "__main__":
    unittest.main()
