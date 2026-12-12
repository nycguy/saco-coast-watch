#!/usr/bin/env python3
"""Deterministically inspect a SacoCast handoff package."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def qualify(root: Path) -> dict[str, int]:
    if not root.is_dir():
        raise SystemExit(f"package root is not a directory: {root}")
    files = sorted(p for p in root.rglob("*") if p.is_file())
    summary_path = root / "processed" / "scenarios" / "scenario-summary.json"
    if not summary_path.exists():
        raise SystemExit(f"required file missing: {summary_path}")
    checkpoint_path = root / "RESEARCH-CHECKPOINT.json"
    if not checkpoint_path.exists():
        raise SystemExit(f"required file missing: {checkpoint_path}")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary.get("schema_version") != 1:
        raise SystemExit("unexpected scenario schema version")
    scenarios = summary.get("scenarios")
    if not isinstance(scenarios, list):
        raise SystemExit("scenario list is missing")
    return {
        "regular_file_count": len(files),
        "extracted_bytes": sum(p.stat().st_size for p in files),
        "scenario_schema_version": int(summary["schema_version"]),
        "scenario_count": len(scenarios),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(qualify(args.root), sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
