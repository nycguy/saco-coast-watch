#!/usr/bin/env python3
"""Render a compact research figure from the archive-wide JSON product."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--atlas", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = json.loads(args.atlas.read_text())
    annual = data["annual_catalog"]
    years = sorted(annual)
    episodes = [data["episode_distribution"]["episode_count"]]

    figure, axes = plt.subplots(2, 1, figsize=(10, 8), constrained_layout=True)
    axes[0].bar(years, [annual[y]["threshold_episodes"] for y in years], color="#2563eb", label="12-ft episodes")
    axes[0].plot(years, [annual[y]["above_13"] for y in years], color="#f59e0b", marker="o", label="13-ft episodes")
    axes[0].plot(years, [annual[y]["above_14"] for y in years], color="#dc2626", marker="o", label="14-ft episodes")
    axes[0].set_ylabel("Qualified episodes")
    axes[0].set_title("Portland 8418150 qualified threshold episodes by archive year")
    axes[0].legend(loc="upper left")
    axes[0].grid(axis="y", alpha=0.25)

    # The full ranked episode records are stored in the JSON product.
    ranked = data["ranked_episodes"]["top_by_peak_ft_mllw"]
    x = [float(event["portland_peak_ft_mllw"]) for event in ranked]
    y = [float(event["portland_departure_at_peak_ft"]) for event in ranked]
    axes[1].scatter(x, y, c="#0f766e", s=42)
    for event, x_value, y_value in zip(ranked, x, y):
        axes[1].annotate(event["episode_id"].split("-")[-1], (x_value, y_value), fontsize=7, xytext=(3, 3), textcoords="offset points")
    for threshold, color in ((12, "#2563eb"), (13, "#f59e0b"), (14, "#dc2626")):
        axes[1].axvline(threshold, color=color, linewidth=0.8, alpha=0.6)
    axes[1].set_xlabel("Episode peak, ft MLLW")
    axes[1].set_ylabel("Departure at peak, ft")
    axes[1].set_title("Top ten episode peaks and same-timestamp departures")
    axes[1].grid(alpha=0.25)
    figure.savefig(args.output, dpi=160)
    plt.close(figure)


if __name__ == "__main__":
    main()
