#!/usr/bin/env python3
"""Extract ZIP archives only when every member stays inside the destination."""
from __future__ import annotations

import argparse
import os
import zipfile
from pathlib import Path


def safe_extract(archive: Path, destination: Path) -> None:
    destination = destination.resolve()
    with zipfile.ZipFile(archive) as zf:
        members = zf.infolist()
        for member in members:
            name = member.filename
            if not name or os.path.isabs(name):
                raise ValueError(f"unsafe absolute ZIP member: {name!r}")
            target = (destination / name).resolve()
            if target != destination and destination not in target.parents:
                raise ValueError(f"unsafe path traversal ZIP member: {name!r}")
        destination.mkdir(parents=True, exist_ok=True)
        for member in members:
            zf.extract(member, destination)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    safe_extract(args.archive, args.destination)
    print(f"extracted {args.archive} to {args.destination}")


if __name__ == "__main__":
    main()
