#!/usr/bin/env python3
"""Create a compact QA figure from recovered E911 geometry and terrain profiles."""
from __future__ import annotations

import argparse
import ast
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


def lines(geometry):
    if geometry["type"] == "LineString":
        yield geometry["coordinates"]
    elif geometry["type"] in ("MultiLineString", "Polygon"):
        for part in geometry["coordinates"]:
            if geometry["type"] == "Polygon":
                yield part
            else:
                yield part
    elif geometry["type"] == "MultiPolygon":
        for poly in geometry["coordinates"]:
            for ring in poly:
                yield ring


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--roads", type=Path, required=True)
    p.add_argument("--low-points", type=Path, required=True)
    p.add_argument("--profiles", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    roads = json.loads(a.roads.read_text())
    low = json.loads(a.low_points.read_text())
    rows = list(csv.DictReader(a.profiles.open(newline="")))
    fig, (ax_map, ax_profile) = plt.subplots(1, 2, figsize=(12, 5.5), gridspec_kw={"width_ratios": [1.15, 1]})
    for feature in roads["features"]:
        name = feature["properties"].get("ST_FULLNAME", "")
        color = "#c0392b" if name in ("Eagle Avenue", "Island View Avenue") else "#aeb6bf"
        for line in lines(feature["geometry"]):
            xs, ys = zip(*line)
            ax_map.plot(xs, ys, color=color, lw=2.0 if color != "#aeb6bf" else 0.45, alpha=0.9 if color != "#aeb6bf" else 0.65)
    for feature in low["features"]:
        n = feature["properties"]["road_name"]
        if n not in ("Eagle Avenue", "Island View Avenue"):
            continue
        x, y = feature["geometry"]["coordinates"]
        z_m = feature["properties"]["elevation_m_navd88"]
        ax_map.scatter([x], [y], s=55, zorder=5, label=n)
        ax_map.annotate(f"{n}\n{z_m * 3.280839895:.2f} ft", (x, y), xytext=(5, 5), textcoords="offset points", fontsize=8)
    ax_map.set_title("Saco Pilot 01 road alignment and terrain minima")
    ax_map.set_xlabel("Easting, EPSG:26919 (m)")
    ax_map.set_ylabel("Northing, EPSG:26919 (m)")
    ax_map.set_aspect("equal", adjustable="box")
    ax_map.legend(loc="best", fontsize=8)
    for name, color in (("Eagle Avenue", "#c0392b"), ("Island View Avenue", "#2471a3")):
        r = next(r for r in rows if r["road_name"] == name)
        profile = ast.literal_eval(r["profile"])
        x = [p["distance_m"] for p in profile]
        z = [p["elevation_m_navd88"] * 3.280839895 for p in profile]
        ax_profile.plot(x, z, color=color, lw=2, label=name)
    ax_profile.set_title("Native 1 m centerline terrain profiles")
    ax_profile.set_xlabel("Distance along clipped centerline (m)")
    ax_profile.set_ylabel("Elevation (ft NAVD88)")
    ax_profile.grid(alpha=0.25)
    ax_profile.legend(fontsize=8)
    fig.suptitle("SCI-002 S3 terrain QA, terrain baseline only", fontsize=13)
    fig.tight_layout()
    a.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.output, dpi=180)
    print(a.output)


if __name__ == "__main__":
    main()
