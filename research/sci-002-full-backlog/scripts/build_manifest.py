#!/usr/bin/env python3
"""Create a deterministic manifest for the local S5-S8 package."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def digest(path: Path, root: Path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return {"path": str(path.relative_to(root)), "bytes": path.stat().st_size, "sha256": h.hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    entries = []
    for path in sorted(args.root.rglob("*")):
        if path.is_file() and path != args.output:
            entries.append(digest(path, args.root))
    payload = {
        "assignment": "SCI-002 full backlog S5/S6/S7/S8",
        "root": str(args.root),
        "deterministic": True,
        "excluded_self": True,
        "files": entries,
    }
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
