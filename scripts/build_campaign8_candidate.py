#!/usr/bin/env python3
"""Build an immutable, development-only Campaign VIII review candidate."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
from pathlib import Path

try:
    from scripts.build_platform_artifact import build
except ModuleNotFoundError:
    from build_platform_artifact import build

UTC = dt.timezone.utc
SCIENCE_CHECKPOINT = "71180294d32fba2334d637ac956296ea2e8b0f03"
SCIENCE_EXTENSION_CHECKPOINT = "c15348a97ae20ce9b26c8fe467e16b3ea2401650"
SCIENCE_EXTERNAL_EVIDENCE_EXTENSION_CHECKPOINT = "f02e334bbae8f89fb2efc24770a8b8f9ab0b78e6"
SCIENCE_EXTENSION_IV_CHECKPOINT = "318b589c62c6e2aaa3e3c335b9d3117ba1d17d40"
SCIENCE_EXTENSION_V_SOURCE_CHECKPOINT = "e738631d0578254ab79b61042050bd6723af8bc4"
SCIENCE_EXTENSION_V_HANDOFF_CHECKPOINT = "2daf200486ed6dd52ad6907f8de45906d4459d95"
SCIENCE_EXTENSION_VI_SOURCE_CHECKPOINT = "45a5c8ff996d06f0812d30bbb1289a67d60d1dec"
SCIENCE_EXTENSION_VI_HANDOFF_DECLARED_CHECKPOINT = "2daf200486ed6dd52ad6907f8de45906d4459d95"
SCIENCE_EXTENSION_VII_SOURCE_CHECKPOINT = "53de6e622415fa63e7f90763d70ce465719b86b5"
SCIENCE_EXTENSION_VII_PRODUCER_BASIS_CHECKPOINT = "1878e165295329eb4cfe5d2567b1bd14fd0f0889"
SCIENCE_EXTENSION_VIII_CHECKPOINT = "7406a92a184c76f938e70476ee16dcbd0541d2be"
SCIENCE_FULL_BACKLOG_CHECKPOINT = "68d683ce810b4828d82942caa10f7c523ffc58bf"
SCIENCE_FULL_BACKLOG_CONTINUATION_CHECKPOINT = "36c268fe7f52c8b484ed7a73f936db455f106057"
GIS_SOURCE_CHECKPOINT = "b86a0fd89142a7ca03838d08fc97792d49741586"
ROADWAY_QC_CHECKPOINT = "3b171b69d7a2b136b3c35e31d8403ce78c054f6d"


def git_value(*args: str, fallback: str) -> str:
    try:
        return subprocess.check_output(["git", *args], text=True).strip() or fallback
    except (OSError, subprocess.CalledProcessError):
        return fallback


def ensure_clean_source_tree() -> None:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        check=False,
        capture_output=True,
        text=True,
    )
    if status.returncode != 0:
        raise RuntimeError("cannot verify source tree cleanliness")
    if status.stdout.strip():
        raise RuntimeError("candidate source tree is dirty; commit or remove all changes before building")


def build_candidate(output: Path, *, offline: bool, commit: str | None = None, branch: str | None = None) -> dict:
    manifest = build(output, offline=offline)
    # Campaign VIII owns the candidate branding, while the shared platform
    # manifest remains the historical Campaign VII platform artifact.
    web_manifest_path = output / "manifest.webmanifest"
    web_manifest = json.loads(web_manifest_path.read_text(encoding="utf-8"))
    web_manifest["name"] = "SacoCast Coastal Intelligence · Campaign VIII Review"
    web_manifest_path.write_text(json.dumps(web_manifest, indent=2) + "\n", encoding="utf-8")
    source_commit = commit or git_value("rev-parse", "HEAD", fallback="unresolved")
    source_branch = branch or git_value("branch", "--show-current", fallback="unresolved")
    candidate = {
        "schema_version": 1,
        "task": "ENG-009",
        "campaign": "VIII",
        "candidate_id": f"sacocast-campaign8-{source_commit[:12]}",
        "source_commit": source_commit,
        "source_branch": source_branch,
        "upstream_science_checkpoint": SCIENCE_CHECKPOINT,
        "science_extension_checkpoint": SCIENCE_EXTENSION_CHECKPOINT,
        "science_external_evidence_extension_checkpoint": SCIENCE_EXTERNAL_EVIDENCE_EXTENSION_CHECKPOINT,
        "science_extension_iv_checkpoint": SCIENCE_EXTENSION_IV_CHECKPOINT,
        "science_extension_v_source_checkpoint": SCIENCE_EXTENSION_V_SOURCE_CHECKPOINT,
        "science_extension_v_handoff_checkpoint": SCIENCE_EXTENSION_V_HANDOFF_CHECKPOINT,
        "science_extension_v_status": "corrected_research_only_consumer",
        "science_extension_vi_source_checkpoint": SCIENCE_EXTENSION_VI_SOURCE_CHECKPOINT,
        "science_extension_vi_handoff_declared_checkpoint": SCIENCE_EXTENSION_VI_HANDOFF_DECLARED_CHECKPOINT,
        "science_extension_vi_status": "research_only_compact_products_verified_at_branch_head",
        "science_extension_vii_source_checkpoint": SCIENCE_EXTENSION_VII_SOURCE_CHECKPOINT,
        "science_extension_vii_producer_basis_checkpoint": SCIENCE_EXTENSION_VII_PRODUCER_BASIS_CHECKPOINT,
        "science_extension_vii_status": "qualified_research_only_compact_consumer",
        "science_extension_viii_checkpoint": SCIENCE_EXTENSION_VIII_CHECKPOINT,
        "science_extension_viii_status": "qualified_research_only_archive_catalogue_and_spatial_consumer",
        "science_full_backlog_checkpoint": SCIENCE_FULL_BACKLOG_CHECKPOINT,
        "science_full_backlog_status": "qualified_research_only_hash_bound_consumer_with_open_scientific_gates",
        "science_full_backlog_continuation_checkpoint": SCIENCE_FULL_BACKLOG_CONTINUATION_CHECKPOINT,
        "science_full_backlog_continuation_status": "sanitized_research_only_incremental_evidence_with_open_scientific_gates",
        "gis_source_checkpoint": GIS_SOURCE_CHECKPOINT,
        "roadway_qc_handoff_checkpoint": ROADWAY_QC_CHECKPOINT,
        "roadway_qc": "research-only terrain-centerline consumer; 145 values retained; pavement survey unsupported",
        "pavement_ground_check": "research-only class-2 ground-return check; access and interior windows remain distinct; not a pavement survey",
        "gis_manifest": {"path": "research/gis-005/artifact-manifest.json", "artifact_count": 27, "total_bytes": 25445058, "status": "verified_compact_research_derivatives"},
        "built_at": dt.datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "review_boundary": "development-only; nonproduction static review; no production target",
        "production_connection": False,
        "worker_d1_connection": False,
        "subscriber_enrollment": False,
        "recurring_job": False,
        "https_review_required": True,
        "research_gallery": "research.html",
        "legacy_routes_preserved": ["../index.html", "../eastcast/index.html", "index.html"],
    }
    candidate_path = output / "data/review-candidate.json"
    candidate_path.write_text(json.dumps(candidate, indent=2) + "\n", encoding="utf-8")
    relative = candidate_path.relative_to(output).as_posix()
    manifest.update({"campaign": "VIII", "candidate": candidate})
    manifest["datasets"][relative] = {"path": relative, "bytes": candidate_path.stat().st_size, "sha256": hashlib.sha256(candidate_path.read_bytes()).hexdigest(), "max_bytes": 256 * 1024}
    (output / "data/publication-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--commit")
    parser.add_argument("--branch")
    args = parser.parse_args()
    ensure_clean_source_tree()
    manifest = build_candidate(args.output, offline=args.offline, commit=args.commit, branch=args.branch)
    print(json.dumps({"artifact": str(args.output), "candidate_id": manifest["candidate"]["candidate_id"], "datasets": len(manifest["datasets"]), "offline": args.offline}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
