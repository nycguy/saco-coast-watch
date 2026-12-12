#!/usr/bin/env python3
"""Independent, dependency-free qualification of an assembled Campaign VI artifact.

This intentionally inspects the emitted artifact rather than importing the
application. Browser behavior is covered separately by the repository smoke
test; this check verifies release boundaries, integrity, PWA wiring and the
fail-closed notification/GIS contracts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


REQUIRED = (
    "index.html", "styles.css", "app.mjs", "controls.mjs", "data-contract.mjs",
    "time-format.mjs", "manifest.webmanifest", "push-sw.js",
    "vendor/leaflet-1.9.4.js", "data/publication-manifest.json",
    "data/locations/v1.json", "data/source-register.json",
)


def fail(message: str, failures: list[str]) -> None:
    failures.append(message)


def qualify(root: Path) -> dict:
    failures: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            fail(f"missing required artifact file: {relative}", failures)

    if failures:
        return {"status": "failed", "failures": failures}

    html = (root / "index.html").read_text(encoding="utf-8")
    app = (root / "app.mjs").read_text(encoding="utf-8")
    worker = (root / "push-sw.js").read_text(encoding="utf-8")
    formatter = (root / "time-format.mjs").read_text(encoding="utf-8")
    manifest = json.loads((root / "manifest.webmanifest").read_text(encoding="utf-8"))
    publication = json.loads((root / "data/publication-manifest.json").read_text(encoding="utf-8"))
    locations = json.loads((root / "data/locations/v1.json").read_text(encoding="utf-8"))

    for match in re.findall(r'(?:src|href)="([^"]+)"', html):
        if not match.startswith(("http://", "https://", "#")) and not (root / match).is_file():
            fail(f"HTML asset does not exist: {match}", failures)
    if 'src="vendor/leaflet-1.9.4.js"' not in html:
        fail("platform does not load its local Leaflet runtime", failures)
    if "unpkg.com" in html or "cdn.jsdelivr.net/npm/leaflet" in html:
        fail("platform boot has a CDN Leaflet dependency", failures)

    if manifest.get("id") != "./" or manifest.get("display") != "standalone":
        fail("PWA manifest identity/display is not Campaign VI qualified", failures)
    for icon in manifest.get("icons", []):
        if not (root / icon["src"]).is_file():
            fail(f"PWA icon missing: {icon['src']}", failures)

    datasets = publication.get("datasets", {})
    if not isinstance(datasets, dict) or not datasets:
        fail("publication manifest has no dataset entries", failures)
    for relative, record in datasets.items():
        path = root / relative
        if not path.is_file():
            fail(f"publication dataset missing: {relative}", failures)
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != record.get("sha256"):
            fail(f"publication hash mismatch: {relative}", failures)

    if "formatEastern" not in app or "Time (Eastern)" not in app or "Valid start (Eastern)" not in app:
        fail("Eastern display contract is not visible in the emitted application", failures)
    if "${esc(item.at)} · local review fixture" in app:
        fail("raw notification timestamp is displayed without Eastern formatting", failures)
    if "America/New_York" not in formatter:
        fail("shared formatter does not declare America/New_York", failures)

    if "caches.open" in worker or "addEventListener('fetch'" in worker:
        fail("push worker contains an unqualified offline-data cache", failures)
    if "freshDataRequired: true" not in worker or "notificationclick" not in worker:
        fail("push worker is missing fresh-data/click safety contract", failures)
    if "release_boundary\": \"development-only; no production target\"" not in json.dumps(publication):
        fail("publication manifest does not retain development-only boundary", failures)
    if not locations.get("locations") or not locations.get("default_location_id"):
        fail("public location registry is incomplete", failures)

    emitted = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in root.rglob("*.mjs"))
    if "drive.google.com" in emitted or "drive.usercontent.google.com" in emitted:
        fail("private GIS storage URL leaked into emitted application", failures)

    return {"status": "qualified" if not failures else "failed", "failures": failures,
            "datasets": len(datasets), "locations": len(locations.get("locations", [])),
            "release_boundary": publication.get("release_boundary")}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    args = parser.parse_args()
    result = qualify(args.artifact)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "qualified" else 1


if __name__ == "__main__":
    sys.exit(main())
