#!/usr/bin/env python3
"""Parse NOAA/NCEI fixed-width A93 soundings without changing their datum."""

from __future__ import annotations

import argparse
import gzip
import json
import statistics
from pathlib import Path


def parse(path: Path) -> dict:
    records = []
    type_counts = {}
    code_counts = {}
    for line in gzip.open(path, "rt", encoding="ascii"):
        lat = int(line[8:17]) / 1_000_000
        lon = int(line[17:27]) / 1_000_000
        value = int(line[27:33])
        value_type = int(line[33])
        code = line[34:37]
        type_counts[str(value_type)] = type_counts.get(str(value_type), 0) + 1
        code_counts[code] = code_counts.get(code, 0) + 1
        if value != 999999 and value_type == 0 and code == "711":
            records.append((lat, lon, value / 10))
    depths = [record[2] for record in records]
    return {"record_count": sum(type_counts.values()), "known_soundings": len(records),
            "value_type_counts": type_counts, "cartographic_code_counts": code_counts,
            "bbox_wgs84": {"min_lat": min(r[0] for r in records), "max_lat": max(r[0] for r in records),
                            "min_lon": min(r[1] for r in records), "max_lon": max(r[1] for r in records)},
            "value_units": "meters, tenths implied by A93 code 711",
            "value_min_m": min(depths), "value_median_m": statistics.median(depths),
            "value_max_m": max(depths), "negative_value_count": sum(x < 0 for x in depths),
            "zero_value_count": sum(x == 0 for x in depths),
            "positive_value_count": sum(x > 0 for x in depths)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(parse(args.input), indent=2) + "\n")


if __name__ == "__main__":
    main()
