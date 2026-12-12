#!/usr/bin/env python3
"""Run QA-001 qualification probes and write machine-readable evidence."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from release_qualification import scan_artifact, summarize


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--artifact", type=Path, default=None)
    parser.add_argument("--evidence", type=Path, default=None)
    args = parser.parse_args()
    repo = args.repo.resolve()
    artifact = (args.artifact or repo / "dist").resolve()
    if not (artifact / "index.html").is_file():
        subprocess.run([sys.executable, str(repo / "scripts/build_validation_artifact.py"), str(artifact)], check=True)
    result = {
        "schema_version": 1,
        "task": "QA-001",
        "checked_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "repository": "nycguy/saco-coast-watch",
        "branch": "research/coastal-platform-release-qualification",
        "artifact": str(artifact.relative_to(repo)) if artifact.is_relative_to(repo) else str(artifact),
        "result": summarize(scan_artifact(repo, artifact)),
    }
    evidence = args.evidence or repo / "docs/qa-001/evidence/release-qualification.json"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 2 if result["result"]["release_blocked"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

