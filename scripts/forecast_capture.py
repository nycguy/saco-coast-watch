#!/usr/bin/env python3
"""Capture immutable forecast-source bytes with a bounded retention contract.

The capture layer stores source bytes separately from the normalized archive. It
never turns a response into an issued forecast unless the source parser records
an actual issuance time. Files and chunks are written atomically and every
manifest entry carries both the whole-file and per-chunk SHA-256 values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from scripts.forecast_archive import DEFAULT_MAX_BYTES, fetch_bytes

UTC = timezone.utc
MAX_CHUNK_BYTES = 20 * 1024 * 1024


def _iso(value: datetime) -> str:
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def chunk_bytes(payload: bytes, *, chunk_bytes: int = MAX_CHUNK_BYTES) -> list[dict]:
    if not isinstance(chunk_bytes, int) or chunk_bytes <= 0 or chunk_bytes > MAX_CHUNK_BYTES:
        raise ValueError("chunk_bytes must be positive and no larger than 20 MiB")
    chunks = []
    for index, start in enumerate(range(0, len(payload), chunk_bytes)):
        chunk = payload[start : start + chunk_bytes]
        chunks.append({
            "index": index,
            "size_bytes": len(chunk),
            "sha256": _sha256(chunk),
        })
    return chunks


def capture_source(url: str, output_dir: Path, *, filename: str | None = None, max_bytes: int = DEFAULT_MAX_BYTES, timeout: float = 15, chunk_size: int = MAX_CHUNK_BYTES) -> dict:
    raw, retrieved_at = fetch_bytes(url, timeout=timeout, max_bytes=max_bytes)
    safe_name = filename or url.rstrip("/").rsplit("/", 1)[-1] or "source.bin"
    path = output_dir / safe_name
    _atomic_write(path, raw)
    return {
        "schema_version": 1,
        "source_url": url,
        "retrieved_at": _iso(retrieved_at),
        "filename": safe_name,
        "path": str(path),
        "size_bytes": len(raw),
        "sha256": _sha256(raw),
        "chunk_limit_bytes": MAX_CHUNK_BYTES,
        "chunks": chunk_bytes(raw, chunk_bytes=chunk_size),
        "retention_role": "raw_source_evidence",
        "forecast_role": "unclassified_until_source_parser_qualifies_issuance",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--output-dir", type=Path, default=Path("/tmp/fcst001-capture"))
    parser.add_argument("--filename")
    parser.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    args = parser.parse_args()
    result = capture_source(args.url, args.output_dir, filename=args.filename, max_bytes=args.max_bytes)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
