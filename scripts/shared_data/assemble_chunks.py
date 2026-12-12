#!/usr/bin/env python3
"""Verify and reassemble a chunked private research artifact."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def assemble(manifest_path: Path, parts_dir: Path, output: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    with output.open("wb") as destination:
        for part in sorted(manifest["chunks"], key=lambda item: item["sequence"]):
            source = parts_dir / part["file_name"]
            if not source.is_file():
                raise SystemExit(f"missing chunk: {source}")
            if source.stat().st_size != part["size_bytes"]:
                raise SystemExit(f"chunk size mismatch: {source}")
            if digest(source) != part["sha256"]:
                raise SystemExit(f"chunk checksum mismatch: {source}")
            with source.open("rb") as handle:
                while chunk := handle.read(1024 * 1024):
                    destination.write(chunk)
    if output.stat().st_size != manifest["original_size_bytes"]:
        raise SystemExit("reassembled size mismatch")
    actual = digest(output)
    if actual != manifest["original_sha256"]:
        raise SystemExit(f"reassembled checksum mismatch: {actual}")
    print(f"verified {output} size={output.stat().st_size} sha256={actual}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("parts_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assemble(args.manifest, args.parts_dir, args.output)


if __name__ == "__main__":
    main()
