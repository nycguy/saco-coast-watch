import importlib.util
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("une_publication", ROOT / "scripts/une_publication.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UnePublicationTests(unittest.TestCase):
    def setUp(self):
        stamp = datetime(2026, 12, 11, 21, 0, tzinfo=timezone.utc)
        self.good = {"station_id": "Spotter_RamIsland", "source_url": "https://example.invalid/ram.csv", "file_name": "2026-12-10.csv", "raw_sha256": "a" * 64, "status": "available", "headers": ["timestamp", "Hs"], "records": [{"observed_at": "2026-12-10T12:00:00Z", "values": {"Hs": {"raw": "1.0", "normalized": 1.0, "quality": {"raw": "1", "qualified": True}, "qualified": True}}}], "profile": {"records": 1}}
        self.failed = {"station_id": "Spotter_BiddefordPool", "source_url": "https://example.invalid/biddeford.csv", "status": "unavailable", "records": [], "reason": "environment tunnel blocked"}
        self.stamp = stamp

    def test_available_station_is_hashed_and_failed_station_isolated(self):
        publication = MODULE.build([self.good, self.failed], product_id="coastal-intelligence-platform", generated_at=self.stamp)
        manifest = MODULE.verify(publication)
        self.assertEqual(manifest["status"], "available")
        self.assertIn("data/une/Spotter_RamIsland.json", publication["datasets"])
        self.assertEqual(manifest["product_namespace"], "coastal-intelligence-platform:une")
        self.assertEqual(len(manifest["source_health"]), 2)
        self.assertEqual(manifest["source_health"][1]["status"], "unavailable")

    def test_mixed_or_tampered_publication_fails_whole_bundle(self):
        publication = MODULE.build([self.good], product_id="sacocast-candidate", generated_at=self.stamp)
        path = next(iter(publication["datasets"]))
        publication["datasets"][path] = json.dumps({"station_id": "other"})
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            MODULE.verify(publication)

    def test_no_records_remains_unavailable(self):
        publication = MODULE.build([self.failed], product_id="coastal-intelligence-platform", generated_at=self.stamp)
        self.assertEqual(publication["manifest"]["status"], "unavailable")
        self.assertEqual(publication["datasets"], {})
        self.assertEqual(MODULE.verify(publication)["datasets"], {})


if __name__ == "__main__":
    unittest.main()
