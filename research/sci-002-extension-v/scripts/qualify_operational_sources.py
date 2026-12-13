#!/usr/bin/env python3
"""Retrieve bounded public operational samples and produce a QC summary."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import urllib.request
from pathlib import Path


def fetch(url: str, headers=None):
    request = urllib.request.Request(
        url, headers=headers or {"User-Agent": "SacoCast-SCI-002-Extension-V/1.0"}
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        body = response.read()
    return body, {"url": url, "retrieved_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                  "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}


def summarize_rows(columns, rows):
    missing = {column: sum(row[i] in (None, "", "NaN") for row in rows)
               for i, column in enumerate(columns)}
    time_index = columns.index("time") if "time" in columns else None
    times = sorted(row[time_index] for row in rows if row[time_index]) if time_index is not None else []
    return {"rows": len(rows), "columns": columns, "missing_by_column": missing,
            "first_time": times[0] if times else None,
            "last_time": times[-1] if times else None,
            "latest_row": rows[-1] if rows else None}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start", default="2026-12-12T00:00:00Z")
    args = parser.parse_args()
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    datasets = {
        "B01_waves": "time,station,longitude,latitude,depth,significant_wave_height,dominant_wave_period,mean_wave_direction",
        "B01_met": "time,station,longitude,latitude,wind_speed,wind_direction,wind_gust,air_temperature",
        "B01_surface_currents": "time,station,longitude,latitude,depth,current_speed,current_direction",
        "Hohonu_tide_Scarborough_ME": "time,latitude,longitude,navd88_meters,navd88_feet,hohonu_forecast_navd88_meters",
    }
    payload = {"retrieved_at": now, "sources": {}}
    for dataset, select in datasets.items():
        url = ("https://data.neracoos.org/erddap/tabledap/" + dataset +
               ".json?" + select + "&time%3E=" + args.start)
        try:
            body, provenance = fetch(url)
            table = json.loads(body)["table"]
            payload["sources"][dataset] = {"url": url, "provenance": provenance,
                                            "qualification": summarize_rows(table["columnNames"], table["rows"])}
        except Exception as exc:
            payload["sources"][dataset] = {"url": url, "status": "unavailable",
                                            "error": type(exc).__name__ + ": " + str(exc)}
    args.output.write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
