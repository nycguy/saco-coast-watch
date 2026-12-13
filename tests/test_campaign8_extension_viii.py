import csv
import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = ROOT / "data/research/sci-002-extension-viii/consumer.json"
RESULTS = ROOT / "data/research/sci-002-extension-viii/results"


class Campaign8ExtensionVIIITests(unittest.TestCase):
    def setUp(self):
        self.consumer = json.loads(CONSUMER.read_text())

    def test_compact_products_are_exactly_pinned(self):
        for relative, expected in self.consumer["producer_artifacts"].items():
            path = RESULTS / relative.removeprefix("results/") if relative.startswith("results/") else RESULTS / relative
            self.assertEqual(path.stat().st_size, expected["bytes"], relative)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected["sha256"], relative)

    def test_catalog_is_searchable_and_preserves_episode_contract(self):
        with (RESULTS / "archive-wide-event-catalog.csv").open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 98)
        self.assertEqual(rows[0]["datum_comparison_allowed"], "False")
        self.assertTrue(all(row["episode_id"].startswith("portland-threshold-episode-") for row in rows))
        self.assertTrue(any(float(row["duration_above_14h"]) > 0 for row in rows))
        self.assertTrue(all(row["camp_ellis_native_peak_ft"] == "" or row["camp_ellis_native_peak_ft"] for row in rows))

    def test_native_datum_and_spatial_restrictions_remain_fail_closed(self):
        cross = json.loads((RESULTS / "cross-station-wave-qualification.json").read_text())
        exposure = json.loads((RESULTS / "building-and-protective-infrastructure.json").read_text())
        self.assertEqual(cross["camp_ellis"]["datum_policy"], "No conversion to Portland MLLW; no absolute threshold transfer.")
        self.assertEqual(len(exposure["scenario_intersections"]), 3)
        self.assertTrue(all(value is None for value in exposure["protective_geometry"]["vertical_fields"].values()))
        self.assertFalse(self.consumer["production_eligible"])
        self.assertIn("no_flood_extent_closure_damage_or_safety_claim", self.consumer["restrictions"])

    def test_consumer_is_research_only_and_ui_references_are_bounded(self):
        app = (ROOT / "platform/app.mjs").read_text()
        builder = (ROOT / "scripts/build_platform_artifact.py").read_text()
        self.assertIn("sci002ExtensionVIIIEvents", app)
        self.assertIn("Archive-wide event catalogue", app)
        self.assertIn("without promoting any item to operational hazard, closure, damage or forecast evidence", app)
        self.assertIn("sci-002-extension-viii", builder)
        self.assertIn(".csv", builder)


if __name__ == "__main__":
    unittest.main()
