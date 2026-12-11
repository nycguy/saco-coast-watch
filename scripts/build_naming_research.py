#!/usr/bin/env python3
"""Run bounded public collision checks for a Coast/Shore product shortlist.

This is naming research only. It is not trademark, company, domain, or legal
clearance and never changes the product identity.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UTC = dt.timezone.utc
UA = "SacoCast-Campaign-III/1.0 (bounded product-name research; github.com/nycguy/saco-coast-watch)"
CANDIDATES = [
    {"name": "CoastSignal", "rank": 1, "fit": "Signals source-aware conditions, alerts and uncertainty without promising prediction."},
    {"name": "CoastAtlas", "rank": 2, "fit": "Communicates regional maps, historical context and place comparisons."},
    {"name": "ShoreCurrent", "rank": 3, "fit": "Connects current conditions with shore-specific intelligence and remains plain language."},
    {"name": "ShoreLens", "rank": 4, "fit": "Suggests observation and evidence review without claiming a hazard score."},
    {"name": "CoastBeacon", "rank": 5, "fit": "Memorable alert and monitoring metaphor; requires care not to imply live warning service."},
]
EXCLUDED = ["CoastIQ", "ShoreCast"]
REFERENCES = [
    {"name": "NOAA CoastWatch", "url": "https://coastwatch.noaa.gov/", "observation": "Existing public coastal information name; avoid confusing a new product with this program."},
    {"name": "CoastSnap", "url": "https://coastsnap.com/", "observation": "Existing coastal photo-monitoring name; visual monitoring language is already occupied."},
]


def get_json(url: str) -> tuple[int, dict]:
    request = Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json, application/json"})
    try:
        with urlopen(request, timeout=15) as response:
            return response.status, json.loads(response.read(1_000_001).decode("utf-8"))
    except Exception as exc:
        return 0, {"error": type(exc).__name__ + ": " + str(exc)[:160]}


def build(output: Path, *, offline: bool = False, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(UTC).replace(microsecond=0)
    checks = []
    for candidate in CANDIDATES:
        if offline:
            status, payload = 0, {"items": [], "error": "offline deterministic build"}
        else:
            status, payload = get_json("https://api.github.com/search/repositories?q=" + quote(candidate["name"] + " in:name") + "&per_page=5")
        items = payload.get("items") if isinstance(payload, dict) else []
        checks.append({"name": candidate["name"], "http_status": status, "exact_repository_matches": [item.get("html_url") for item in items if str(item.get("name", "")).lower() == candidate["name"].lower()], "top_public_results": [{"name": item.get("full_name"), "url": item.get("html_url")} for item in items[:5]], "interpretation": "No exact repository match observed in this bounded GitHub search; not trademark/domain clearance." if status == 200 and not any(str(item.get("name", "")).lower() == candidate["name"].lower() for item in items) else "Potential public name collision; investigate before any future rename."})
    document = {"schema_version": 1, "generated_at": now.astimezone(UTC).isoformat().replace("+00:00", "Z"), "research_scope": "Bounded public GitHub repository name search plus cited reference landscape; no domain, trademark, purchase, or rename action.", "excluded_names": [{"name": name, "reason": "Explicitly excluded by Campaign III owner request."} for name in EXCLUDED], "ranked_shortlist": CANDIDATES, "reference_landscape": REFERENCES, "public_checks": checks, "limitations": ["GitHub repository search is an incomplete collision signal and can include unrelated results.", "No trademark, business registry, app-store, domain or legal clearance was performed.", "The application remains named Coastal Intelligence Platform on this development branch."]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return document


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "docs/campaign-3/evidence/naming-research.json")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    result = build(args.output, offline=args.offline)
    print(json.dumps({"output": str(args.output), "candidates": len(result["ranked_shortlist"]), "excluded": result["excluded_names"]}, sort_keys=True))
