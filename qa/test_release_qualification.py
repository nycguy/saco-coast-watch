"""Unit tests for QA-001 probes and failure-injection mechanics."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from qa.failure_model import activate
from qa.release_qualification import check_asset_reachability, check_location_contract, check_pwa_identity


class ReleaseQualificationTests(unittest.TestCase):
    def test_failure_injection_never_activates_a_mixed_publication(self):
        body = json.dumps({"schema_version": 1, "value": "good"})
        manifest = {"manifest_schema_version": 1, "publication_id": "p1", "datasets": {"data/a.json": {"sha256": hashlib.sha256(body.encode()).hexdigest()}}}
        self.assertEqual(activate(manifest, {"data/a.json": body}).mode, "independent")
        self.assertEqual(activate(manifest, {}).mode, "unavailable")
        self.assertEqual(activate(manifest, {"data/a.json": "{}"}, {"data/a.json": body}).mode, "last-known-good")
        self.assertEqual(activate(manifest, {"data/a.json": "not json"}, {"data/a.json": body}).mode, "last-known-good")

    def test_asset_probe_catches_missing_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text('<html><script src="missing.js"></script></html>', encoding="utf-8")
            findings = check_asset_reachability(root)
            self.assertTrue(any(item.code == "QA-ASSET-002" for item in findings))

    def test_location_probe_catches_registry_join_defect(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "data/coastal-intelligence.json").write_text(json.dumps({"locations": [{"id": "camp_ellis"}]}), encoding="utf-8")
            (root / "data/locations").mkdir()
            (root / "data/locations/v1.json").write_text(json.dumps({"locations": [{"id": "camp-ellis", "reference": {}}]}), encoding="utf-8")
            findings = check_location_contract(root)
            self.assertTrue(any(item.code == "QA-GEO-002" for item in findings))

    def test_pwa_probe_accepts_distinct_product_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.webmanifest").write_text(json.dumps({"name": "SacoCast", "short_name": "SacoCast"}), encoding="utf-8")
            (root / "platform").mkdir()
            (root / "platform/manifest.webmanifest").write_text(json.dumps({"name": "Coastal Intelligence Platform", "short_name": "Coastal Intel"}), encoding="utf-8")
            (root / "push-sw.js").write_text("const application = 'SacoCast';", encoding="utf-8")
            (root / "platform/push-sw.js").write_text("const tag = 'coastal-intelligence-platform';", encoding="utf-8")
            self.assertEqual(check_pwa_identity(root), [])


if __name__ == "__main__":
    unittest.main()

