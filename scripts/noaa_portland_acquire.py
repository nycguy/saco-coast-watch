#!/usr/bin/env python3
"""Acquire bounded NOAA Portland water levels and predictions."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
STATION = "8418150"


def fetch(product: str, begin: str, end: str, datum: str) -> tuple[bytes, str]:
    params = {
        "product": product,
        "application": "SacoCastResearch",
        "begin_date": begin.replace("-", ""),
        "end_date": end.replace("-", ""),
        "datum": datum,
        "station": STATION,
        "time_zone": "gmt",
        "units": "english",
        "format": "json",
    }
    if product == "predictions":
        params["interval"] = "6"
    url = BASE + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "SacoCast-USGS-research/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), url


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--begin", default="2024-01-08")
    parser.add_argument("--end", default="2024-01-16")
    parser.add_argument("--out", type=Path, default=Path("research-handoff/original/noaa-portland"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = {"station": STATION, "begin": args.begin, "end": args.end, "requests": [],
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for product, name in (("water_level", "water-level-ml lw"), ("predictions", "predictions-ml lw")):
        # The space is removed below to keep the output names stable and readable.
        raw, url = fetch(product, args.begin, args.end, "MLLW")
        filename = ("water-level-ml lw.json" if product == "water_level" else "predictions-ml lw.json").replace(" ", "_")
        path = args.out / filename
        path.write_bytes(raw)
        payload = json.loads(raw)
        points = payload.get("data", payload.get("predictions", []))
        manifest["requests"].append({"product": product, "datum": "MLLW", "url": url,
            "path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "count": len(points), "first": points[0] if points else None, "last": points[-1] if points else None,
            "error": payload.get("error")})
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"requests": len(manifest["requests"]), "points": sum(r["count"] for r in manifest["requests"]),
                      "bytes": sum(r["bytes"] for r in manifest["requests"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
