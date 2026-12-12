#!/usr/bin/env python3
"""Bounded, resumable acquisition for USGS Camp Ellis gage height."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items"
SITE = "USGS-432742070225401"
PARAMETER = "00065"


def request(start: str, end: str, site: str = SITE, parameter: str = PARAMETER, limit: int = 50000) -> tuple[dict, str]:
    params = {"f": "json", "monitoring_location_id": site, "parameter_code": parameter,
              "time": f"{start}Z/{end}Z", "skipGeometry": "true", "limit": str(limit)}
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "SacoCast-USGS-research/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.loads(response.read()), url


def request_url(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "SacoCast-USGS-research/1.0", "Accept": "application/geo+json,application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.loads(response.read())


def acquire(start_year: int, end_year: int, out: Path, site: str = SITE, parameter: str = PARAMETER) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"source": BASE, "site": site, "parameter_code": parameter,
                "chunks": [], "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for year in range(start_year, end_year + 1):
        start, end = f"{year}-01-01T00:00:00", f"{year + 1}-01-01T00:00:00"
        path = out / f"{year}.json"
        if path.exists():
            raw = path.read_bytes()
            payload = json.loads(raw)
            features = payload.get("features", [])
            manifest["chunks"].append({"year": year, "url": None, "path": str(path),
                                       "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                                       "number_returned": len(features), "pagination_pages": payload.get("pagination_pages"),
                                       "first": features[0].get("properties", {}).get("time") if features else None,
                                       "last": features[-1].get("properties", {}).get("time") if features else None,
                                       "status": "already_present"})
            continue
        first, url = request(start, end, site=site, parameter=parameter)
        features = list(first.get("features", []))
        pages = 1
        next_url = next((link.get("href") for link in first.get("links", []) if link.get("rel") == "next"), None)
        while next_url:
            page = request_url(next_url)
            features.extend(page.get("features", []))
            pages += 1
            next_url = next((link.get("href") for link in page.get("links", []) if link.get("rel") == "next"), None)
        payload = dict(first)
        payload["features"] = features
        payload["numberReturned"] = len(features)
        payload["pagination_pages"] = pages
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        path.write_bytes(raw)
        manifest["chunks"].append({"year": year, "url": url, "path": str(path),
                                   "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                                   "number_returned": len(features), "pagination_pages": pages,
                                   "first": payload.get("features", [{}])[0].get("properties", {}).get("time") if payload.get("features") else None,
                                   "last": payload.get("features", [{}])[-1].get("properties", {}).get("time") if payload.get("features") else None,
                                   "status": "downloaded"})
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-year", type=int, default=2016)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--out", type=Path, default=Path("research-handoff/original/usgs-camp-ellis"))
    parser.add_argument("--site", default=SITE)
    parser.add_argument("--parameter", default=PARAMETER)
    args = parser.parse_args()
    manifest = acquire(args.start_year, args.end_year, args.out, site=args.site, parameter=args.parameter)
    print(json.dumps({"chunks": len(manifest["chunks"]), "bytes": sum(c["bytes"] for c in manifest["chunks"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
