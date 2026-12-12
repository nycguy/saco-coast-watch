#!/usr/bin/env python3
"""Acquire bounded monthly NCEI/NDBC cmanwx files for station 44007."""
from __future__ import annotations

import argparse
import calendar
import concurrent.futures
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://www.ncei.noaa.gov/data/oceans/ndbc/cmanwx"
STATION = "44007"
UA = "SacoCast-NDBC-research/1.0 (+bounded-historical-acquisition)"


def month_keys(begin: str, end: str):
    current = date.fromisoformat(begin[:10]).replace(day=1)
    finish = date.fromisoformat(end[:10]).replace(day=1)
    while current <= finish:
        yield f"{current.year:04d}{current.month:02d}"
        current = date(current.year + (current.month == 12), 1 if current.month == 12 else current.month + 1, 1)


def acquire(begin: str, end: str, out: Path, workers: int = 4, delay: float = 0.5) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    keys = list(month_keys(begin, end))

    def one(key: str) -> dict:
        year, month = key[:4], key[4:]
        filename = f"NDBC_{STATION}_{key}_D6_v00.nc"
        url = f"{BASE}/{year}/{month}/{filename}"
        path = out / year / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {"station": STATION, "month": key, "url": url, "path": str(path), "status": "pending"}
        if path.exists():
            raw_sha = hashlib.sha256(path.read_bytes()).hexdigest()
            row.update({"status": "already_present", "bytes": path.stat().st_size, "sha256": raw_sha})
            return row
        time.sleep(max(0.0, delay))
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/x-netcdf,*/*"})
            with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as handle:
                digest = hashlib.sha256()
                total = 0
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    total += len(chunk)
                    digest.update(chunk)
                    handle.write(chunk)
            temporary.replace(path)
            row.update({"status": "downloaded", "bytes": total, "sha256": digest.hexdigest()})
        except urllib.error.HTTPError as exc:
            if temporary.exists():
                temporary.unlink()
            row.update({"status": "not_found" if exc.code == 404 else "http_error", "http_status": exc.code, "reason": str(exc)})
        except (OSError, urllib.error.URLError) as exc:
            if temporary.exists():
                temporary.unlink()
            row.update({"status": "error", "reason": f"{type(exc).__name__}: {exc}"})
        return row

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 8))) as pool:
        rows = list(pool.map(one, keys))
    manifest = {"schema_version": 1, "station": STATION, "begin": begin, "end": end,
                "source": BASE, "requests": rows,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--begin", default="2016-01-01")
    parser.add_argument("--end", default="2026-12-11")
    parser.add_argument("--out", type=Path, default=Path("research-handoff/original/noaa-ndbc-44007-archive"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--delay", type=float, default=0.5)
    args = parser.parse_args()
    manifest = acquire(args.begin, args.end, args.out, workers=args.workers, delay=args.delay)
    print(json.dumps({"requests": len(manifest["requests"]),
                      "downloaded": sum(r["status"] in {"downloaded", "already_present"} for r in manifest["requests"]),
                      "bytes": sum(r.get("bytes", 0) for r in manifest["requests"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
