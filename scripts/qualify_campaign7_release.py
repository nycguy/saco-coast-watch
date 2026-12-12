#!/usr/bin/env python3
"""Independent qualification of the Campaign VII static review candidate."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from scripts.qualify_campaign6_release import qualify as qualify_campaign6
except ModuleNotFoundError:
    from qualify_campaign6_release import qualify as qualify_campaign6


def qualify(root: Path, review_url: str | None = None) -> dict:
    result = qualify_campaign6(root)
    failures = list(result.get("failures", []))
    candidate_path = root / "data/review-candidate.json"
    manifest_path = root / "data/publication-manifest.json"
    if not candidate_path.is_file():
        failures.append("missing data/review-candidate.json")
        candidate = {}
    else:
        try:
            candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            candidate = {}
            failures.append(f"review candidate JSON is malformed: {exc}")
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("campaign") != "VII":
            failures.append("publication manifest is not marked Campaign VII")
        if manifest.get("candidate", {}).get("candidate_id") != candidate.get("candidate_id"):
            failures.append("publication manifest candidate metadata does not match review-candidate.json")
        if "data/review-candidate.json" not in manifest.get("datasets", {}):
            failures.append("review-candidate.json is not included in the publication hash manifest")
    if candidate.get("task") != "ENG-008" or candidate.get("campaign") != "VII":
        failures.append("candidate task/campaign identity is not ENG-008/Campaign VII")
    if not re.fullmatch(r"[0-9a-f]{40}", str(candidate.get("source_commit", ""))):
        failures.append("candidate source_commit is not an immutable 40-character Git SHA")
    if candidate.get("review_boundary") != "development-only; nonproduction static review; no production target":
        failures.append("candidate review boundary is not development-only")
    for field in ("production_connection", "worker_d1_connection", "subscriber_enrollment", "recurring_job"):
        if candidate.get(field) is not False:
            failures.append(f"candidate safety field {field} is not false")
    if review_url is not None and not review_url.startswith("https://"):
        failures.append("review URL is not HTTPS")
    emitted = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in root.rglob("*") if path.is_file() and path.suffix.lower() in {".html", ".js", ".mjs", ".json", ".css"})
    for forbidden in ("saco-coastal-alerts.mikewiley-nyc.workers.dev", "nycguy.github.io/saco-coast-watch"):
        if forbidden in emitted:
            failures.append(f"production endpoint leaked into candidate: {forbidden}")
    result.update({"status": "qualified" if not failures else "failed", "failures": failures, "campaign": "VII", "candidate_id": candidate.get("candidate_id"), "source_commit": candidate.get("source_commit")})
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--review-url")
    args = parser.parse_args()
    result = qualify(args.artifact, args.review_url)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "qualified" else 1


if __name__ == "__main__":
    sys.exit(main())
