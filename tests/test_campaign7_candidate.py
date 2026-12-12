import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_campaign7_candidate import build_candidate
from scripts.qualify_campaign7_release import qualify


ROOT = Path(__file__).resolve().parents[1]
COMMIT = "0123456789abcdef0123456789abcdef01234567"


class Campaign7CandidateTests(unittest.TestCase):
    def test_candidate_is_immutable_and_qualified(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "candidate"
            build_candidate(artifact, offline=True, commit=COMMIT, branch="implementation/coastal-platform-campaign-7")
            result = qualify(artifact, "https://review.example.invalid/campaign7/")
            self.assertEqual(result["status"], "qualified", result)
            candidate = json.loads((artifact / "data/review-candidate.json").read_text())
            self.assertEqual(candidate["source_commit"], COMMIT)
            self.assertFalse(candidate["production_connection"])
            manifest = json.loads((artifact / "data/publication-manifest.json").read_text())
            self.assertIn("data/review-candidate.json", manifest["datasets"])

    def test_candidate_qualifier_rejects_http_review_url(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "candidate"
            build_candidate(artifact, offline=True, commit=COMMIT, branch="implementation/coastal-platform-campaign-7")
            result = qualify(artifact, "http://review.example.invalid/")
            self.assertEqual(result["status"], "failed")
            self.assertIn("review URL is not HTTPS", result["failures"])


if __name__ == "__main__":
    unittest.main()
