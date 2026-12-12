#!/usr/bin/env python3
"""Build an immutable, development-only Campaign VII review candidate."""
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


def git_value(*args: str, fallback: str) -> str:
    try:
        return subprocess.check_output(["git", *args], text=True).strip() or fallback
    except (OSError, subprocess.CalledProcessError):
        return fallback


def build_candidate(output: Path, *, offline: bool, commit: str | None = None, branch: str | None = None) -> dict:
    manifest = build(output, offline=offline)
    source_commit = commit or git_value("rev-parse", "HEAD", fallback="unresolved")
    source_branch = branch or git_value("branch", "--show-current", fallback="unresolved")
    candidate = {
        "schema_version": 1,
        "task": "ENG-008",
        "campaign": "VII",
        "candidate_id": f"sacocast-campaign7-{source_commit[:12]}",
        "source_commit": source_commit,
        "source_branch": source_branch,
        "built_at": dt.datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "review_boundary": "development-only; nonproduction static review; no production target",
        "production_connection": False,
        "worker_d1_connection": False,
        "subscriber_enrollment": False,
        "recurring_job": False,
        "https_review_required": True,
    }
    candidate_path = output / "data/review-candidate.json"
    candidate_path.write_text(json.dumps(candidate, indent=2) + "\n", encoding="utf-8")
    relative = candidate_path.relative_to(output).as_posix()
    manifest["campaign"] = "VII"
    manifest["candidate"] = candidate
    manifest["datasets"][relative] = {
        "path": relative,
        "bytes": candidate_path.stat().st_size,
        "sha256": hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
        "max_bytes": 256 * 1024,
    }
    (output / "data/publication-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--commit")
    parser.add_argument("--branch")
    args = parser.parse_args()
    manifest = build_candidate(args.output, offline=args.offline, commit=args.commit, branch=args.branch)
    candidate = manifest["candidate"]
    print(json.dumps({"artifact": str(args.output), "candidate_id": candidate["candidate_id"], "datasets": len(manifest["datasets"]), "offline": args.offline}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
