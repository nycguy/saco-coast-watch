#!/usr/bin/env python3
"""Create compact research evidence charts from derived outputs."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "charts"


def run() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with rasterio.open(ROOT / "processed/terrain/terrain_10m_unconditioned.tif") as source:
        terrain = source.read(1)
        bounds = source.bounds
    masked = np.where(terrain == -999999, np.nan, terrain)
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    image = ax.imshow(masked, extent=(bounds.left, bounds.right, bounds.bottom, bounds.top), cmap="terrain")
    ax.set_title("Saco Bay bounded 10 m research terrain\nNAVD88-labelled source-preserving mosaic")
    ax.set_xlabel("Easting, EPSG:6348")
    ax.set_ylabel("Northing, EPSG:6348")
    fig.colorbar(image, ax=ax, label="Elevation (m)")
    fig.tight_layout()
    fig.savefig(OUT / "terrain-10m-overview.png")
    plt.close(fig)

    with (ROOT / "processed/roads/road_elevation_profiles.csv").open(newline="", encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    minimums = np.array([float(row["minimum_elevation_m_navd88"]) for row in rows])
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.hist(minimums, bins=30, color="#2c7fb8", edgecolor="white")
    ax.set_title("Sampled minimum terrain along public coastal road centerlines")
    ax.set_xlabel("Minimum sampled terrain (m NAVD88)")
    ax.set_ylabel("Segment count")
    fig.tight_layout()
    fig.savefig(OUT / "road-minimum-elevation-histogram.png")
    plt.close(fig)

    summary = json.loads((ROOT / "processed/scenarios/scenario-summary.json").read_text())
    levels = [row["water_level_m_navd88"] for row in summary["scenarios"]]
    area = [row["connected_land_area_km2_at_10m_grid"] for row in summary["scenarios"]]
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    ax.plot(levels, area, marker="o", color="#d95f02")
    ax.set_title("Hypothetical connected land area by local NAVD88 scenario")
    ax.set_xlabel("Hypothetical water surface (m NAVD88)")
    ax.set_ylabel("Connected land area (km², 10 m grid)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "static-scenario-area.png")
    plt.close(fig)


if __name__ == "__main__":
    run()
