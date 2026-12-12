import importlib.util
import json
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

    def test_supplemental_library_preserves_datum_and_provenance_boundaries(self):
        library = json.loads((ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json").read_text())
        self.assertEqual(len(library["evidence"]), 16)
        camp = next(item for item in library["evidence"] if item["evidence_id"] == "E-2024-01-13-CAMP-ELLIS-001")
        portland = next(item for item in library["evidence"] if item["evidence_id"] == "E-2024-01-13-PORTLAND-001")
        self.assertNotEqual(camp["impact"]["measurement"]["datum"], portland["impact"]["measurement"]["datum"])
        self.assertIn("must not be converted", " ".join(camp["limitations"]))

    def test_supplemental_road_records_do_not_invent_coordinates_or_depth(self):
        library = json.loads((ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json").read_text())
        roads = [item for item in library["evidence"] if item["claim_type"] == "road_closure"]
        self.assertGreaterEqual(len(roads), 4)
        self.assertTrue(all(item["location"]["latitude"] is None for item in roads if item["location"]["location_precision"] == "road_corridor"))
        self.assertTrue(all("depth" in " ".join(item["limitations"]).lower() or "inundation survey" in " ".join(item["limitations"]).lower() for item in roads))


if __name__ == "__main__":
    unittest.main()
