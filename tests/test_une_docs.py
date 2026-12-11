import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNE = ROOT / "docs/campaign-3/une"


class UneDocumentationTests(unittest.TestCase):
    def test_inventory_and_acquisition_manifest_are_explicitly_nonoperational(self):
        inventory = json.loads((UNE / "UNE-SOURCE-INVENTORY.json").read_text(encoding="utf-8"))
        manifest = json.loads((UNE / "UNE-ACQUISITION-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(inventory["retrieval"]["status"], "environment_blocked")
        self.assertEqual(inventory["records_or_observations_count"], None)
        self.assertEqual(manifest["status"], "blocked_before_provider_response")
        self.assertEqual(manifest["totals"]["files_acquired"], 0)
        self.assertEqual(manifest["totals"]["bytes_acquired"], 0)

    def test_manifest_covers_all_bounded_probe_sources(self):
        manifest = json.loads((UNE / "UNE-ACQUISITION-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual({item["source_id"] for item in manifest["sources"]}, {"UNE_PORTAL", "UNE_BOX_ROOT", "USGS_CAMP_ELLIS"})
        self.assertTrue(manifest["selection_policy"]["daily_and_monthly_deduplicated"])
        self.assertTrue(manifest["selection_policy"]["raw_sha256_required"])


if __name__ == "__main__":
    unittest.main()
