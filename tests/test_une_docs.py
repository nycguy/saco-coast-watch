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
        self.assertEqual(manifest["status"], "partial_bounded")
        self.assertEqual(manifest["totals"]["files_acquired"], 1)
        self.assertEqual(manifest["totals"]["unique_observations"], 10)
        self.assertEqual(manifest["totals"]["bytes_acquired"], 3605)

    def test_manifest_covers_all_bounded_probe_sources(self):
        manifest = json.loads((UNE / "UNE-ACQUISITION-MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual({item["source_id"] for item in manifest["sources"]}, {"UNE_PORTAL", "UNE_BOX_ROOT", "USGS_CAMP_ELLIS"})
        self.assertEqual(next(item for item in manifest["sources"] if item["source_id"] == "USGS_CAMP_ELLIS")["retrieval_status"], "available_bounded")
        self.assertTrue(manifest["selection_policy"]["daily_and_monthly_deduplicated"])
        self.assertTrue(manifest["selection_policy"]["raw_sha256_required"])

    def test_usgs_camp_ellis_capture_is_bounded_and_not_portland_thresholded(self):
        capture = json.loads((ROOT / "data/usgs-camp-ellis.json").read_text(encoding="utf-8"))
        self.assertEqual(capture["site"]["site_id"], "432742070225401")
        self.assertEqual(capture["observation_count"], len(capture["observations"]))
        self.assertEqual(capture["measurement"]["unit"], "ft")
        self.assertIsNone(capture["measurement"]["measurement_datum"])
        self.assertEqual(capture["qualified_observation_count"], 0)
        self.assertFalse(capture["thresholds"]["portland_thresholds_applied"])

    def test_usgs_event_samples_are_bounded_and_source_native(self):
        capture = json.loads((ROOT / "data/usgs-camp-ellis-event-samples.json").read_text(encoding="utf-8"))
        self.assertEqual({event["event_id"] for event in capture["events"]}, {"january-2024", "december-2022"})
        self.assertTrue(all(event["approval_status"] == "Approved" and len(event["observations"]) == 10 for event in capture["events"]))
        self.assertIsNone(capture["measurement"]["measurement_datum"])
        self.assertTrue(any("not a complete event reconstruction" in limitation for limitation in capture["limitations"]))


if __name__ == "__main__":
    unittest.main()
