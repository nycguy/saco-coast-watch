"""Campaign VIII full-backlog consumer and research-boundary checks."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = ROOT / "data/research/sci-002-full-backlog/consumer.json"
RESEARCH = ROOT / "research/sci-002-full-backlog"


def test_full_backlog_consumer_is_pinned_and_research_only() -> None:
    consumer = json.loads(CONSUMER.read_text(encoding="utf-8"))
    assert consumer["source_checkpoint"] == "68d683ce810b4828d82942caa10f7c523ffc58bf"
    assert consumer["production_eligible"] is False
    assert "no_scheduled_collection" in consumer["restrictions"]
    assert consumer["cross_station_contract"]["forecast_eligible_pairs"] == 0
    assert consumer["terrain_and_network_contract"]["vertical_reference"] == "NAVD88 / Geoid18 context"


def test_declared_compact_products_match_sanitized_research_handoff() -> None:
    consumer = json.loads(CONSUMER.read_text(encoding="utf-8"))
    for relative, expected in consumer["producer_artifacts"].items():
        source = RESEARCH / relative
        assert source.is_file(), relative
        assert source.stat().st_size == expected["bytes"], relative
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected["sha256"], relative


def test_platform_and_builder_expose_full_backlog_consumer() -> None:
    app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
    builder = (ROOT / "scripts/build_platform_artifact.py").read_text(encoding="utf-8")
    candidate = (ROOT / "scripts/build_campaign8_candidate.py").read_text(encoding="utf-8")
    assert "sci002FullBacklog" in app
    assert "Archive-to-gate evidence explorer" in app
    assert "sci-002-full-backlog" in builder
    assert "68d683ce810b4828d82942caa10f7c523ffc58bf" in candidate
