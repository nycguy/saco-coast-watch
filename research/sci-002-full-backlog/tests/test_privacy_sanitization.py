import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
PROHIBITED_KEY = re.compile(
    r'"(?:drive_file_id|drive_folder_id|provider_file_id|provider_folder_id|signed_url|access_token|client_secret)"\s*:',
    re.IGNORECASE,
)
PROHIBITED_URL = re.compile(
    r'https?://(?:drive\.google\.com|docs\.google\.com|[^\s/]+\.oaiusercontent\.com)/',
    re.IGNORECASE,
)


class PublishedPackagePrivacyTests(unittest.TestCase):
    def test_published_package_contains_no_storage_identifier_fields_or_urls(self):
        violations = []
        for path in ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix.lower() in {".png", ".pyc"}:
                continue
            text = path.read_text(errors="replace")
            if PROHIBITED_KEY.search(text) or PROHIBITED_URL.search(text):
                violations.append(str(path.relative_to(ROOT)))
        self.assertEqual(violations, [])

    def test_recovery_ledger_preserves_scientific_integrity_without_provider_id(self):
        ledger = (ROOT / "results/s0-source-recovery.json").read_text()
        self.assertIn('"downloaded_bytes": 15520183', ledger)
        self.assertIn('"downloaded_sha256":', ledger)
        self.assertIn('"provider_identifiers_published": false', ledger)


if __name__ == "__main__":
    unittest.main()
