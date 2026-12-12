#!/usr/bin/env python3
"""Build the compact private FCST-002 per-slot evidence bundle."""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path

MAX_BUNDLE_BYTES = 1 * 1024 * 1024
INCLUDE = ("collection-manifest.json", "evidence.json", "verification.json", "pair-inventory.json", "checksums.json")


class BundleError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_bundle(source_dir: Path, output: Path, max_bytes: int = MAX_BUNDLE_BYTES) -> dict:
    files = []
    for name in INCLUDE:
        path = source_dir / name
        if not path.is_file():
            raise BundleError(f"required compact evidence file is missing: {name}")
        files.append({"name": name, "size_bytes": path.stat().st_size, "sha256": sha256(path)})
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix="fcst-002-bundle-", suffix=".zip", dir=output.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(temporary_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for item in files:
                archive.write(source_dir / item["name"], item["name"])
            manifest = {"schema_version": 1, "task": "FCST-002", "files": files}
            archive.writestr("bundle-manifest.json", json.dumps(manifest, sort_keys=True, indent=2) + "\n")
        size = temporary_path.stat().st_size
        if size > max_bytes:
            raise BundleError(f"bundle exceeds per-run cap: {size} > {max_bytes}")
        temporary_path.replace(output)
        return {"path": output.as_posix(), "size_bytes": size, "sha256": sha256(output), "files": files}
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_bundle(args.source, args.output)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
