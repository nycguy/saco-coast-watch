#!/usr/bin/env python3
"""Verify the public cross-origin data-delivery branch and its manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
import re
from build_data_manifest import DATASETS


def fetch(url, attempts=1):
    request = urllib.request.Request(url, headers={"Origin": "https://nycguy.github.io", "Accept": "application/json"})
    last_error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                headers = {key.lower(): value for key, value in response.headers.items()}
                if response.status != 200:
                    raise RuntimeError(f"{url}: HTTP {response.status}")
                if headers.get("access-control-allow-origin") not in ("*", "https://nycguy.github.io"):
                    raise RuntimeError(f"{url}: browser CORS header is missing")
                return response.read(), headers
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code not in (404, 503) or attempt == attempts - 1:
                raise
            time.sleep(5)
    raise last_error or RuntimeError(f"{url}: delivery did not respond")


def resolve(base):
    """Discovery can be stale; all payload reads are pinned to one commit."""
    pointer, _ = fetch(base.rstrip('/') + '/publication.json?check=' + str(time.time_ns()))
    pointer = json.loads(pointer)
    revision = pointer.get('revision', '')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise RuntimeError('invalid publication revision')
    match = re.fullmatch(r'https://raw.githubusercontent.com/([^/]+/[^/]+)/data-delivery/current', base.rstrip('/'))
    if not match:
        raise RuntimeError('unsupported discovery origin')
    return f'https://raw.githubusercontent.com/{match[1]}/{revision}/current'


def verify(base, fetch_attempts=None):
    """Verify one delivery URL, including CORS, cache policy, JSON, and hashes."""
    raw, headers = fetch(base.rstrip("/") + "/manifest.json", attempts=12 if fetch_attempts is None else fetch_attempts)
    manifest = json.loads(raw)
    if manifest.get("manifest_schema_version") != 1:
        raise RuntimeError("unsupported independent manifest schema")
    cache = headers.get("cache-control", "")
    if "max-age=" not in cache:
        raise RuntimeError("manifest cache policy is not observable")
    if set(manifest.get("datasets", {})) != set(DATASETS):
        raise RuntimeError("incomplete publication dataset set")
    for logical, meta in manifest.get("datasets", {}).items():
        if meta.get('path') != 'current/' + logical:
            raise RuntimeError(f'{logical}: invalid publication path')
        data, _ = fetch(base.rstrip("/") + "/" + meta["path"].removeprefix("current/"), attempts=3 if fetch_attempts is None else fetch_attempts)
        received = hashlib.sha256(data).hexdigest()
        if received != meta.get("sha256"):
            raise RuntimeError(f"{logical}: SHA-256 received {received}, manifest expects {meta.get('sha256')}")
        doc = json.loads(data)
        if not isinstance(doc, dict) or (meta.get('schema_version') is not None and doc.get('schema_version') != meta['schema_version']):
            raise RuntimeError(f'{logical}: invalid dataset schema')
    archive = manifest.get('history_archive')
    if archive:
        if not re.fullmatch(r'[0-9a-f]{40}', archive.get('revision', '')):
            raise RuntimeError('invalid archive revision')
        match = re.fullmatch(r'https://raw.githubusercontent.com/([^/]+/[^/]+)/[^/]+/current', base.rstrip('/'))
        if not match: raise RuntimeError('invalid archive origin')
        data, _ = fetch(f'https://raw.githubusercontent.com/{match[1]}/{archive["revision"]}/data/webcams/ferry-history/index.json', attempts=3 if fetch_attempts is None else fetch_attempts)
        if hashlib.sha256(data).hexdigest() != archive['sha256']:
            raise RuntimeError('archive index checksum mismatch')
        doc = json.loads(data)
        if doc.get('schema_version') != 1 or not isinstance(doc.get('frames'), list):
            raise RuntimeError('invalid archive index')
    return manifest


def verify_convergence(mutable_base, expected_manifest, attempts=12, delay=5):
    """Wait at most one bounded window for raw branch URLs to serve the verified commit."""
    if attempts < 1:
        raise ValueError("convergence attempts must be positive")
    last_error = None
    for attempt in range(attempts):
        try:
            manifest = verify(resolve(mutable_base), fetch_attempts=1)
            if manifest != expected_manifest and manifest.get("published_at", "") <= expected_manifest.get("published_at", ""):
                raise RuntimeError(
                    f"mutable manifest publication {manifest.get('publication_id')} differs from "
                    f"published commit {expected_manifest.get('publication_id')}"
                )
            return manifest
        except (RuntimeError, ValueError, OSError) as exc:
            last_error = exc
            if attempt < attempts - 1:
                time.sleep(delay)
    raise RuntimeError(f"mutable data delivery did not converge after {attempts} checks: {last_error}") from last_error


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("--mutable-base", help="also wait for the browser-facing branch URL to serve this exact snapshot")
    args = parser.parse_args()
    result = verify(args.base)
    print(f"Published commit data verified: {result['publication_id']} ({len(result['datasets'])} datasets)", flush=True)
    if args.mutable_base:
        result = verify_convergence(args.mutable_base, result)
        print(f"Browser-facing branch data verified: {result['publication_id']} ({len(result['datasets'])} datasets)")
