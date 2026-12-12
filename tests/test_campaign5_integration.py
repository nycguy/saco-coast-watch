import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_platform_artifact import build


ROOT = Path(__file__).resolve().parents[1]


class Campaign5IntegrationTests(unittest.TestCase):
    def test_hybrid_shell_and_isolated_identity_are_present(self):
        app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
        html = (ROOT / "platform/index.html").read_text(encoding="utf-8")
        for label in ("Signal Board", "Coastal Atlas", "Evidence Ledger"):
            self.assertIn(label, html + app)
        self.assertIn("const PRODUCT = 'coastal-intelligence-platform'", app)
        self.assertNotIn("github.io/saco-coast-watch", app)
        self.assertIn("verifyCachedBundle", app)
        self.assertIn("last-known-good", app)

    def test_qualified_operational_and_impact_inputs_are_bounded(self):
        operational = json.loads((ROOT / "data/research/live-001/neracoos-qualification.json").read_text())
        self.assertEqual(operational["provider"], "NERACOOS ERDDAP")
        self.assertEqual(operational["catalog_count"], 285)
        for station in ("UNE_SPOT_32787C", "UNE_SPOT_32905C"):
            self.assertIn(station, operational["observations"])
            self.assertIn("representative_rows", operational["observations"][station])
        evidence = json.loads((ROOT / "data/research/impact-001/evidence-records.json").read_text())
        self.assertEqual(len(json.loads((ROOT / "research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json").read_text())["evidence"]), 16)
        self.assertTrue(all(record["uncertainty"] and record["location_precision"] for record in evidence["records"]))
        self.assertTrue(all("drive.google.com" not in json.dumps(record) for record in evidence["records"]))

    def test_gis_archive_gate_and_native_metadata_are_explicit(self):
        terrain = json.loads((ROOT / "data/research/gis-005/terrain-metadata.json").read_text())
        self.assertTrue(terrain["vertical_reference"].startswith("NAVD88 / Geoid18 context"))
        self.assertGreater(terrain["valid_cells"], 0)
        handoff = (ROOT / "research/gis-005/ARCHIVE-HANDOFF-ADDENDUM.md").read_text(encoding="utf-8")
        self.assertIn("7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c", handoff)
        self.assertIn("blocked", handoff.lower())
        self.assertIn("no floodwater", (ROOT / "platform/app.mjs").read_text(encoding="utf-8").lower())

    def test_forecast_verification_has_no_skill_claim(self):
        report = json.loads((ROOT / "docs/forecast-verification/FCST-001-PAIR-INVENTORY.json").read_text())
        self.assertEqual(report["status"], "insufficient_sample")
        self.assertEqual(report["paired_samples"], 0)
        self.assertIn("no", json.dumps(report).lower())

    def test_campaign5_artifact_contains_app_paths_and_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact"
            manifest = build(artifact, offline=True)
            app = (artifact / "app.mjs").read_text(encoding="utf-8")
            paths = set(re.findall(r"['\"]\./(data/[^'\"]+)", app))
            for relative in paths:
                self.assertTrue((artifact / relative).is_file(), relative)
            self.assertTrue((artifact / "data-contract.mjs").is_file())
            self.assertTrue((artifact / "vendor/leaflet-1.9.4.js").is_file())
            self.assertGreaterEqual(len(manifest["datasets"]), 40)
            for relative, metadata in manifest["datasets"].items():
                path = artifact / relative
                self.assertEqual(path.stat().st_size, metadata["bytes"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), metadata["sha256"], relative)


if __name__ == "__main__":
    unittest.main()
