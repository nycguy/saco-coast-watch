import json
import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.build_campaign8_candidate import build_candidate
from scripts.qualify_campaign8_release import qualify


COMMIT = "0123456789abcdef0123456789abcdef01234567"
ROOT = Path(__file__).resolve().parents[1]


class Campaign8CandidateTests(unittest.TestCase):
    def test_research_candidate_is_pinned_and_non_observational(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "candidate"
            build_candidate(artifact, offline=True, commit=COMMIT, branch="implementation/coastal-platform-campaign-8")
            result = qualify(artifact, "https://review.example.invalid/campaign8/")
            self.assertEqual(result["status"], "qualified", result)
            candidate = json.loads((artifact / "data/review-candidate.json").read_text())
            self.assertEqual(candidate["task"], "ENG-009")
            self.assertEqual(candidate["campaign"], "VIII")
            self.assertEqual(candidate["science_extension_checkpoint"], "c15348a97ae20ce9b26c8fe467e16b3ea2401650")
            self.assertEqual(candidate["science_external_evidence_extension_checkpoint"], "f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6")
            self.assertEqual(candidate["science_extension_viii_checkpoint"], "7406a92a184c76f938e70476ee16dcbd0541d2be")
            self.assertEqual(candidate["science_extension_viii_status"], "qualified_research_only_archive_catalogue_and_spatial_consumer")
            self.assertEqual(candidate["roadway_qc_handoff_checkpoint"], "3b171b69d7a2b136b3c35e31d8403ce78c054f6d")
            self.assertEqual(candidate["gis_manifest"]["artifact_count"], 27)
            self.assertEqual(candidate["gis_manifest"]["total_bytes"], 25445058)
            self.assertFalse(candidate["production_connection"])
            fixture = json.loads((artifact / "data/research/sci-002/sci-002-point-cloud-fixture.json").read_text())
            self.assertFalse(fixture["fixture_is_observation_data"])

    def test_research_candidate_rejects_http_review_url(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "candidate"
            build_candidate(artifact, offline=True, commit=COMMIT, branch="implementation/coastal-platform-campaign-8")
            result = qualify(artifact, "http://review.example.invalid/")
            self.assertEqual(result["status"], "failed")
            self.assertIn("review URL is not HTTPS", result["failures"])

    def test_aoi_lineage_hash_and_legacy_routes_remain_grounded(self):
        lineage = json.loads((ROOT / "data/research/gis-005/aoi-lineage.json").read_text())
        aoi = ROOT / "data/research/gis-005/primary-aoi.geojson"
        self.assertEqual(hashlib.sha256(aoi.read_bytes()).hexdigest(), lineage["resident_versions"][0]["sha256"])
        self.assertTrue((ROOT / "index.html").is_file())
        self.assertTrue((ROOT / "eastcast/index.html").is_file())
        self.assertTrue((ROOT / "eastcast/app.mjs").is_file())
        self.assertIn("research.html", (ROOT / "platform/app.mjs").read_text())
