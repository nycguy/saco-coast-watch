#!/usr/bin/env python3
"""Validate the registry's required fields without third-party dependencies."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REQUIRED = {
    "artifact_id", "dataset_id", "dataset_name", "version", "data_classification",
    "file_name", "file_format", "file_size_bytes", "sha256", "storage_provider",
    "storage_identifier", "access_method", "quality_state", "redistribution_status",
    "last_verified_utc",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    parser.add_argument("schema", type=Path)
    args = parser.parse_args()
    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    json.loads(args.schema.read_text(encoding="utf-8"))
    if not isinstance(registry.get("artifacts"), list):
        raise SystemExit("artifacts must be a list")
    seen: set[str] = set()
    for artifact in registry["artifacts"]:
        missing = REQUIRED - artifact.keys()
        if missing:
            raise SystemExit(f"missing required fields: {sorted(missing)}")
        artifact_id = artifact["artifact_id"]
        if artifact_id in seen:
            raise SystemExit(f"duplicate artifact_id: {artifact_id}")
        seen.add(artifact_id)
        if artifact["data_classification"] not in {"CLASS_A", "CLASS_B", "CLASS_C", "CLASS_D", "CLASS_E"}:
            raise SystemExit(f"invalid classification: {artifact_id}")
        if not re.fullmatch(r"[0-9a-f]{64}", artifact["sha256"]):
            raise SystemExit(f"invalid sha256: {artifact_id}")
        if artifact["file_size_bytes"] < 0:
            raise SystemExit(f"invalid size: {artifact_id}")
        if not artifact["redistribution_status"]:
            raise SystemExit(f"missing redistribution status: {artifact_id}")
    print(f"validated {len(seen)} artifacts")


if __name__ == "__main__":
    main()
