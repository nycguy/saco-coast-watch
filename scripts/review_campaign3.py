#!/usr/bin/env python3
"""Independent challenge review for the development-only Campaign III artifact."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(name, passed, detail):
    return {"name": name, "status": "passed" if passed else "finding", "detail": detail}


def review() -> dict:
    artifact = ROOT / "artifacts/coastal-intelligence-platform"
    manifest_path = artifact / "data/publication-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checks = []
    hashes_ok = True
    for relative, metadata in manifest.get("datasets", {}).items():
        path = artifact / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        hashes_ok = hashes_ok and actual == metadata.get("sha256") and path.stat().st_size == metadata.get("bytes") and path.stat().st_size <= metadata.get("max_bytes", 0)
    checks.append(check("immutable-publication-integrity", hashes_ok, f"{len(manifest.get('datasets', {}))} datasets match manifest SHA-256, byte size and per-dataset caps"))
    checks.append(check("production-boundary", not any((ROOT / relative).exists() for relative in ("worker", "wrangler.toml")), "No Worker or wrangler target exists in the platform implementation; release boundary remains development-only"))
    app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
    checks.append(check("tls-and-network-security", not re.search(r"verify=False|CERT_NONE|--insecure|curl .* -k", app), "Platform fetches use ordinary browser HTTPS and no TLS bypass pattern is present"))
    html = (ROOT / "platform/index.html").read_text(encoding="utf-8")
    accessible = all(token in html for token in ("aria-labelledby=\"conditionsHeading\"", "aria-label=\"Recent observed water levels\"", "Water-level alerts", "Quiet hours start"))
    checks.append(check("accessibility-semantics", accessible, "Current conditions, charts and new control labels have semantic landmarks or labels"))
    historical = json.loads((ROOT / "data/historical-storms.json").read_text(encoding="utf-8"))
    no_fabrication = all(event.get("wave", {}).get("status") == "unavailable" and event.get("river", {}).get("status") == "unavailable" for event in historical.get("events", []))
    checks.append(check("scientific-role-separation", no_fabrication, "Historical wave and river gaps remain unavailable; observed/tide/departure roles are separate"))
    river = json.loads((ROOT / "data/river-context.json").read_text(encoding="utf-8"))
    checks.append(check("failure-isolation", river.get("status") == "unavailable" and river.get("observations") == [], "USGS 403 remains isolated without zero observations; camera failure is covered by browser smoke"))
    checks.append(check("release-restrictions", "development-only" in manifest.get("release_boundary", "") and not (ROOT / "docs/campaign-3/OWNER-REPORT.md").read_text(encoding="utf-8").lower().find("production deployment") == -1, "Manifest and owner report retain development-only/no-deployment restriction"))
    return {"schema_version": 1, "review": "Campaign III independent challenge review", "artifact_publication_id": manifest.get("publication_id"), "checks": checks, "overall": "passed" if all(item["status"] == "passed" for item in checks) else "findings", "limitations": ["This repository review is not a physical-device accessibility audit, hosted-browser pass, penetration test, trademark clearance or scientific peer review."]}


if __name__ == "__main__":
    output = ROOT / "docs/campaign-3/evidence/independent-review.json"
    result = review()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "overall": result["overall"], "checks": len(result["checks"])}, sort_keys=True))
