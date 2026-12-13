"""Campaign VIII full-backlog consumer and research-boundary checks."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = ROOT / "data/research/sci-002-full-backlog/consumer.json"
CONTINUATION = ROOT / "data/research/sci-002-full-backlog/continuation-consumer.json"
RESEARCH = ROOT / "research/sci-002-full-backlog"


class Campaign8FullBacklogTests(unittest.TestCase):
    def test_full_backlog_consumer_is_pinned_and_research_only(self) -> None:
        consumer = json.loads(CONSUMER.read_text(encoding="utf-8"))
        self.assertEqual(consumer["source_checkpoint"], "68d683ce810b4828d82942caa10f7c523ffc58bf")
        self.assertIs(consumer["production_eligible"], False)
        self.assertIn("no_scheduled_collection", consumer["restrictions"])
        self.assertEqual(consumer["cross_station_contract"]["forecast_eligible_pairs"], 0)
        self.assertEqual(consumer["terrain_and_network_contract"]["vertical_reference"], "NAVD88 / Geoid18 context")


    def test_declared_compact_products_match_sanitized_research_handoff(self) -> None:
        consumer = json.loads(CONSUMER.read_text(encoding="utf-8"))
        for relative, expected in consumer["producer_artifacts"].items():
            source = RESEARCH / relative
            self.assertTrue(source.is_file(), relative)
            self.assertEqual(source.stat().st_size, expected["bytes"], relative)
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), expected["sha256"], relative)


    def test_platform_and_builder_expose_full_backlog_consumer(self) -> None:
        app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
        builder = (ROOT / "scripts/build_platform_artifact.py").read_text(encoding="utf-8")
        candidate = (ROOT / "scripts/build_campaign8_candidate.py").read_text(encoding="utf-8")
        self.assertIn("sci002FullBacklog", app)
        self.assertIn("Archive-to-gate evidence explorer", app)
        self.assertIn("sci002Continuation", app)
        self.assertIn("Independent-readiness evidence", app)
        self.assertIn("sci-002-full-backlog", builder)
        self.assertIn("68d683ce810b4828d82942caa10f7c523ffc58bf", candidate)


    def test_continuation_handoff_is_hash_bound_and_fail_closed(self) -> None:
        consumer = json.loads(CONTINUATION.read_text(encoding="utf-8"))
        self.assertEqual(consumer["source_checkpoint"], "36c268fe7f52c8b484ed7a73f936db455f106057")
        self.assertIs(consumer["production_eligible"], False)
        self.assertEqual(consumer["ndbc_benchmark"]["record_level_qc1_qc3"], "blocked_private_profile_bytes_not_materialized")
        self.assertEqual(consumer["building_geometry"]["exact_aoi_features"], 361)
        self.assertEqual(consumer["road_alignment"]["island_view_street_discrepancy_m"], 0.17)
        gates = consumer["bathymetry_and_validation"]
        self.assertIs(gates["common_vertical_reference"], False)
        self.assertIs(gates["independent_spatial_flood_validation"], False)
        self.assertEqual(consumer["artifact_hashes"]["gate_qualification"], "4ba39d21f5dc355b23dc69e2dafb52598683b6fcf5dde3fdb0157792a1acf9ea")


    def test_continuation_handoff_manifest_and_copy_are_exact(self) -> None:
        handoff = RESEARCH / "CONTINUATION-HANDOFF.md"
        manifest = RESEARCH / "results/continuation/manifest.json"
        self.assertEqual(hashlib.sha256(handoff.read_bytes()).hexdigest(), "ea25df08105956ec391d60709609752e33b6ab053a1a18f877227c61c4ea109d")
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(), "f85e17e2627ab02e8d9d58a496e07e8972a58874ef2e24b5e9b4c2cd8e970736")
