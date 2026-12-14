#!/usr/bin/env python3
"""Independent qualification of the Campaign VIII static review candidate."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

try:
    from scripts.qualify_campaign6_release import qualify as qualify_campaign6
except ModuleNotFoundError:
    from qualify_campaign6_release import qualify as qualify_campaign6

try:
    from scripts.validate_road_elevation_qc import validate as validate_road_qc
except ModuleNotFoundError:
    from validate_road_elevation_qc import validate as validate_road_qc

try:
    from scripts.validate_sci002_extension_iv import validate as validate_extension_iv
except ModuleNotFoundError:
    from validate_sci002_extension_iv import validate as validate_extension_iv

try:
    from scripts.validate_island_view_street_identity import validate as validate_island_view_street
except ModuleNotFoundError:
    from validate_island_view_street_identity import validate as validate_island_view_street


def qualify(root: Path, review_url: str | None = None) -> dict:
    base = qualify_campaign6(root)
    failures = list(base.get("failures", []))
    candidate_path = root / "data/review-candidate.json"
    candidate = json.loads(candidate_path.read_text(encoding="utf-8")) if candidate_path.is_file() else {}
    publication = json.loads((root / "data/publication-manifest.json").read_text(encoding="utf-8")) if (root / "data/publication-manifest.json").is_file() else {}
    required = ("research.html", "research.css", "research.mjs", "data/research/sci-002/sci-002-integration.json", "data/research/sci-002/sci-002-point-cloud-fixture.json", "data/research/sci-002-extension-iv/pavement-ground-consumer.json", "data/research/sci-002-extension-v/consumer.json", "data/research/sci-002-extension-vi/consumer.json", "data/research/sci-002-extension-viii/consumer.json", "data/research/sci-002-full-backlog/continuation-consumer.json", "data/research/sci-002-full-backlog/results/continuation/manifest.json", "data/research/gis-005/aoi-lineage.json", "data/research/gis-005/road-elevation-qc.json", "data/research/gis-005/road-low-points.geojson")
    for relative in required:
        if not (root / relative).is_file(): failures.append(f"missing Campaign VIII artifact: {relative}")
    if candidate.get("task") != "ENG-009" or candidate.get("campaign") != "VIII": failures.append("candidate task/campaign identity is not ENG-009/Campaign VIII")
    if not re.fullmatch(r"[0-9a-f]{40}", str(candidate.get("source_commit", ""))): failures.append("candidate source_commit is not an immutable 40-character Git SHA")
    if candidate.get("upstream_science_checkpoint") != "71180294d32fba2334d637ac956296ea2e8b0f03": failures.append("SCI-002 checkpoint is not pinned to the verified handoff")
    if candidate.get("science_extension_checkpoint") != "c15348a97ae20ce9b26c8fe467e16b3ea2401650": failures.append("SCI-002 Extension II checkpoint is not pinned")
    if candidate.get("science_external_evidence_extension_checkpoint") != "f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6": failures.append("SCI-002 Extension III checkpoint is not pinned")
    if candidate.get("science_extension_iv_checkpoint") != "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40": failures.append("SCI-002 Extension IV checkpoint is not pinned")
    if candidate.get("science_extension_v_source_checkpoint") != "e738631d0578254ab79b61042050bd6723af8bc4": failures.append("SCI-002 Extension V source checkpoint is not pinned")
    if candidate.get("science_extension_v_handoff_checkpoint") != "2daf200486ed6dd52ad6907f8de45906d4459d95": failures.append("SCI-002 Extension V handoff checkpoint is not pinned")
    if candidate.get("science_extension_v_status") != "corrected_research_only_consumer": failures.append("SCI-002 Extension V consumer status is not qualified")
    if candidate.get("science_extension_vi_source_checkpoint") != "45a5c8ff996d06f0812d30bbb1289a67d60d1dec": failures.append("SCI-002 Extension VI source checkpoint is not pinned")
    if candidate.get("science_extension_vi_handoff_declared_checkpoint") != "2daf200486ed6dd52ad6907f8de45906d4459d95": failures.append("SCI-002 Extension VI declared handoff is not preserved")
    if candidate.get("science_extension_vi_status") != "research_only_compact_products_verified_at_branch_head": failures.append("SCI-002 Extension VI status is not qualified")
    if candidate.get("science_extension_viii_checkpoint") != "7406a92a184c76f938e70476ee16dcbd0541d2be": failures.append("SCI-002 Extension VIII checkpoint is not pinned")
    if candidate.get("science_extension_viii_status") != "qualified_research_only_archive_catalogue_and_spatial_consumer": failures.append("SCI-002 Extension VIII status is not qualified")
    if candidate.get("science_full_backlog_checkpoint") != "68d683ce810b4828d82942caa10f7c523ffc58bf": failures.append("SCI-002 full-backlog checkpoint is not pinned")
    if candidate.get("science_full_backlog_status") != "qualified_research_only_hash_bound_consumer_with_open_scientific_gates": failures.append("SCI-002 full-backlog status is not qualified")
    if candidate.get("science_full_backlog_continuation_checkpoint") != "36c268fe7f52c8b484ed7a73f936db455f106057": failures.append("SCI-002 continuation checkpoint is not pinned")
    if candidate.get("science_full_backlog_continuation_status") != "sanitized_research_only_incremental_evidence_with_open_scientific_gates": failures.append("SCI-002 continuation status is not research-only")
    if candidate.get("roadway_qc_handoff_checkpoint") != "3b171b69d7a2b136b3c35e31d8403ce78c054f6d": failures.append("roadway QC handoff checkpoint is not pinned")
    gis_manifest = candidate.get("gis_manifest") or {}
    if gis_manifest.get("artifact_count") != 27 or gis_manifest.get("total_bytes") != 25445058 or gis_manifest.get("status") != "verified_compact_research_derivatives": failures.append("GIS-005 compact manifest is not qualified")
    if publication.get("campaign") != "VIII": failures.append("publication manifest is not marked Campaign VIII")
    web_manifest = root / "manifest.webmanifest"
    if web_manifest.is_file():
        try:
            identity = json.loads(web_manifest.read_text(encoding="utf-8"))
            if identity.get("name") != "SacoCast Coastal Intelligence · Campaign VIII Review":
                failures.append("Campaign VIII web manifest name is not the candidate identity")
        except (OSError, json.JSONDecodeError):
            failures.append("Campaign VIII web manifest is not valid JSON")
    if review_url is not None and not review_url.startswith("https://"): failures.append("review URL is not HTTPS")
    integration = root / "data/research/sci-002/sci-002-integration.json"
    if integration.is_file():
        handoff = json.loads(integration.read_text(encoding="utf-8"))
        if handoff.get("visualization", {}).get("fixture_is_observation_data") is not False: failures.append("research fixture is not explicitly non-observational")
        if handoff.get("private_archive", {}).get("redistributed") is not False: failures.append("private SCI-002 archive is marked as redistributed")
    try:
        validate_road_qc(root)
    except (OSError, ValueError) as error:
        failures.append(f"roadway QC consumer validation failed: {error}")
    try:
        validate_extension_iv(root)
    except (OSError, ValueError) as error:
        failures.append(f"SCI-002 Extension IV consumer validation failed: {error}")
    try:
        validate_island_view_street(root)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        failures.append(f"Island View Street derivative identity validation failed: {error}")
    extension_viii = root / "data/research/sci-002-extension-viii/consumer.json"
    if extension_viii.is_file():
        try:
            consumer = json.loads(extension_viii.read_text(encoding="utf-8"))
            if consumer.get("source_checkpoint") != "7406a92a184c76f938e70476ee16dcbd0541d2be": failures.append("Extension VIII consumer source checkpoint is not exact")
            if consumer.get("production_eligible") is not False: failures.append("Extension VIII consumer is not research-only")
            if "no_flood_extent_closure_damage_or_safety_claim" not in consumer.get("restrictions", []): failures.append("Extension VIII spatial restriction is missing")
            for relative, expected in (consumer.get("producer_artifacts") or {}).items():
                path = root / "data/research/sci-002-extension-viii" / relative
                if not path.is_file():
                    failures.append(f"missing Extension VIII product: {relative}")
                    continue
                if path.stat().st_size != expected.get("bytes") or hashlib.sha256(path.read_bytes()).hexdigest() != expected.get("sha256"):
                    failures.append(f"Extension VIII product hash/size mismatch: {relative}")
            catalog = root / "data/research/sci-002-extension-viii/results/archive-wide-event-catalog.csv"
            with catalog.open(newline="", encoding="utf-8") as handle:
                if len(list(csv.DictReader(handle))) != 98: failures.append("Extension VIII catalogue does not contain 98 episodes")
        except (OSError, ValueError, KeyError) as error:
            failures.append(f"SCI-002 Extension VIII consumer validation failed: {error}")
    full_backlog = root / "data/research/sci-002-full-backlog/consumer.json"
    if not full_backlog.is_file():
        failures.append("missing SCI-002 full-backlog consumer")
    else:
        try:
            consumer = json.loads(full_backlog.read_text(encoding="utf-8"))
            if consumer.get("source_checkpoint") != "68d683ce810b4828d82942caa10f7c523ffc58bf": failures.append("full-backlog consumer source checkpoint is not exact")
            if consumer.get("production_eligible") is not False: failures.append("full-backlog consumer is not research-only")
            for relative, expected in (consumer.get("producer_artifacts") or {}).items():
                path = root / "data/research/sci-002-full-backlog" / relative
                if not path.is_file():
                    failures.append(f"missing full-backlog product: {relative}")
                    continue
                if path.stat().st_size != expected.get("bytes") or hashlib.sha256(path.read_bytes()).hexdigest() != expected.get("sha256"):
                    failures.append(f"full-backlog product hash/size mismatch: {relative}")
            if consumer.get("cross_station_contract", {}).get("forecast_eligible_pairs") != 0: failures.append("full-backlog forecast gate is not zero eligible")
            if "no_scheduled_collection" not in consumer.get("restrictions", []): failures.append("full-backlog scheduled collection restriction is missing")
        except (OSError, ValueError, KeyError) as error:
            failures.append(f"SCI-002 full-backlog consumer validation failed: {error}")
    continuation = root / "data/research/sci-002-full-backlog/continuation-consumer.json"
    if not continuation.is_file():
        failures.append("missing SCI-002 full-backlog continuation consumer")
    else:
        try:
            consumer = json.loads(continuation.read_text(encoding="utf-8"))
            if consumer.get("source_checkpoint") != "36c268fe7f52c8b484ed7a73f936db455f106057": failures.append("SCI-002 continuation source checkpoint is not exact")
            if consumer.get("production_eligible") is not False: failures.append("SCI-002 continuation is not research-only")
            if consumer.get("ndbc_benchmark", {}).get("record_level_qc1_qc3") != "blocked_private_profile_bytes_not_materialized": failures.append("continuation NDBC QC boundary is missing")
            if consumer.get("building_geometry", {}).get("exact_aoi_features") != 361: failures.append("continuation building audit count is not exact")
            if consumer.get("road_alignment", {}).get("island_view_street_discrepancy_m") != 0.17: failures.append("continuation Island View Street discrepancy is not preserved")
            gates = consumer.get("bathymetry_and_validation", {})
            if gates.get("common_vertical_reference") is not False or gates.get("independent_spatial_flood_validation") is not False: failures.append("continuation scientific gates are not closed explicitly")
            expected_hashes = {"continuation_handoff": "ea25df08105956ec391d60709609752e33b6ab053a1a18f877227c61c4ea109d", "continuation_manifest": "f85e17e2627ab02e8d9d58a496e07e8972a58874ef2e24b5e9b4c2cd8e970736", "ndbc_verification": "f897f4fb8d2f6987cff62ab80851108466a65f2549fd50af8a6d97260e1b1246", "roads_alignment_audit": "b84a44dc4dd4ea18f3dd6de7905e54ebac9a22fb760c29057820b1d377216270", "building_geometry_audit": "2a664efeafe81a3cb26cc2f81811cc63c37cc28d136a44cf551d095cf4813cd9", "gate_qualification": "4ba39d21f5dc355b23dc69e2dafb52598683b6fcf5dde3fdb0157792a1acf9ea"}
            if consumer.get("artifact_hashes") != expected_hashes: failures.append("continuation artifact hashes do not match the qualified handoff")
            manifest = root / "data/research/sci-002-full-backlog/results/continuation/manifest.json"
            if hashlib.sha256(manifest.read_bytes()).hexdigest() != "f85e17e2627ab02e8d9d58a496e07e8972a58874ef2e24b5e9b4c2cd8e970736": failures.append("continuation manifest hash is not exact")
        except (OSError, ValueError, KeyError) as error:
            failures.append(f"SCI-002 continuation consumer validation failed: {error}")
    legacy = candidate.get("legacy_routes_preserved", [])
    if "../index.html" not in legacy or "../eastcast/index.html" not in legacy: failures.append("legacy root and EastCast routes are not recorded as preserved")
    emitted = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in root.rglob("*") if path.is_file() and path.suffix.lower() in {".html", ".js", ".mjs", ".json", ".css"})
    for forbidden in ("saco-coastal-alerts.mikewiley-nyc.workers.dev", "nycguy.github.io/saco-coast-watch", "drive.google.com", "drive.usercontent.google.com"):
        if forbidden in emitted: failures.append(f"restricted or production endpoint leaked into candidate: {forbidden}")
    base.update({"status": "qualified" if not failures else "failed", "failures": failures, "campaign": "VIII", "candidate_id": candidate.get("candidate_id"), "source_commit": candidate.get("source_commit")})
    return base


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--review-url")
    args = parser.parse_args()
    result = qualify(args.artifact, args.review_url)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "qualified" else 1


if __name__ == "__main__":
    sys.exit(main())
