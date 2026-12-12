#!/usr/bin/env python3
"""Acquire bounded monthly NOAA Portland observations and predictions.

The CO-OPS six-minute endpoint rejects long historical requests.  This client
uses calendar-month requests, retains each original JSON response and writes a
manifest with request URLs, counts and SHA-256 checksums.  It never converts
the station datum or synthesizes missing observations.
"""
from __future__ import annotations

import argparse
import calendar
import concurrent.futures
import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
STATION = "8418150"
UA = "SacoCast-NOAA-research/1.0 (+bounded-historical-acquisition)"


def months(begin: str, end: str):
    start = date.fromisoformat(begin[:10]).replace(day=1)
    finish = date.fromisoformat(end[:10]).replace(day=1)
    current = start
    while current <= finish:
        last = calendar.monthrange(current.year, current.month)[1]
        yield current.isoformat(), date(current.year, current.month, last).isoformat()
        current = date(current.year + (current.month == 12), 1 if current.month == 12 else current.month + 1, 1)


def fetch(product: str, begin: str, end: str, datum: str = "MLLW") -> tuple[bytes, str]:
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
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), url


def acquire(begin: str, end: str, out: Path, workers: int = 2, delay: float = 0.5) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(product, month_begin, month_end)
            for month_begin, month_end in months(begin, end)
            for product in ("water_level", "predictions")]

    def one(job):
        product, month_begin, month_end = job
        year, month = month_begin[:4], month_begin[5:7]
        path = out / year / month / f"{product}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raw = path.read_bytes()
            payload = json.loads(raw)
            points = payload.get("data", payload.get("predictions", []))
            return {"product": product, "begin": month_begin, "end": month_end,
                    "url": None, "path": str(path), "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(), "count": len(points),
                    "status": "already_present", "error": payload.get("error")}
        time.sleep(max(0.0, delay))
        raw, url = fetch(product, month_begin, month_end)
        path.write_bytes(raw)
        payload = json.loads(raw)
        points = payload.get("data", payload.get("predictions", []))
        return {"product": product, "begin": month_begin, "end": month_end,
                "url": url, "path": str(path), "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(), "count": len(points),
                "error": payload.get("error")}

    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 4))) as pool:
        futures = [pool.submit(one, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: (row["begin"], row["product"]))
    manifest = {"schema_version": 1, "station": STATION, "datum": "MLLW",
                "begin": begin, "end": end, "requests": rows,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--begin", default="2016-04-21")
    parser.add_argument("--end", default="2026-12-11")
    parser.add_argument("--out", type=Path, default=Path("research-handoff/original/noaa-portland-archive"))
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--delay", type=float, default=0.5)
    args = parser.parse_args()
    manifest = acquire(args.begin, args.end, args.out, workers=args.workers, delay=args.delay)
    print(json.dumps({"requests": len(manifest["requests"]),
                      "points": sum(item["count"] for item in manifest["requests"]),
                      "bytes": sum(item["bytes"] for item in manifest["requests"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
