#!/usr/bin/env python3
"""Verify a staged artifact's exact size and SHA-256."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("--size", type=int)
    args = parser.parse_args()
    if not args.path.is_file():
        raise SystemExit(f"artifact unavailable: {args.path}")
    actual_size = args.path.stat().st_size
    actual_hash = digest(args.path)
    if args.size is not None and actual_size != args.size:
        raise SystemExit(f"size mismatch: expected {args.size}, got {actual_size}")
    if actual_hash != args.sha256:
        raise SystemExit(f"checksum mismatch: expected {args.sha256}, got {actual_hash}")
    print(f"verified size={actual_size} sha256={actual_hash}")


if __name__ == "__main__":
    main()
