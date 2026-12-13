#!/usr/bin/env python3
"""Audit recovered native-1 m terrain road profiles without reacquiring source data.

The input profiles are sampled on Maine E911 centerlines. They are terrain
profiles, not a pavement survey. The explicit distinction is part of the
qualification result and prevents the result being presented as a roadway
closure threshold.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

METRES_TO_FEET = 3.280839895013123
TARGETS = ("Eagle Avenue", "Island View Avenue", "Surf Street")


def summarize(rows: list[dict[str, str]], name: str) -> dict:
    selected = [r for r in rows if r["road_name"].strip().casefold() == name.casefold()]
    if not selected:
        raise ValueError(f"missing road profile: {name}")
    mins = [float(r["minimum_elevation_m_navd88"]) for r in selected]
    maxes = [float(r["maximum_elevation_m_navd88"]) for r in selected]
    lengths = [float(r["length_m_inside_primary_aoi"]) for r in selected]
    return {
        "road_name": name,
        "segment_count": len(selected),
        "profile_sample_count": sum(int(r["sample_count"]) for r in selected),
        "valid_sample_count": sum(int(r["valid_sample_count"]) for r in selected),
        "length_m_inside_primary_aoi": round(sum(lengths), 6),
        "minimum_centerline_terrain_m_navd88": round(min(mins), 6),
        "minimum_centerline_terrain_ft_navd88": round(min(mins) * METRES_TO_FEET, 6),
        "maximum_centerline_terrain_m_navd88": round(max(maxes), 6),
        "maximum_centerline_terrain_ft_navd88": round(max(maxes) * METRES_TO_FEET, 6),
        "prior_extension_viii_ft_navd88": {
            "Eagle Avenue": 8.793,
            "Island View Avenue": 9.514,
        }.get(name),
        "interpretation": "native 1 m terrain sampled on a public E911 centerline; not measured pavement, curb, driveway, or closure elevation",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profiles", type=Path, required=True)
    parser.add_argument("--archive-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = list(csv.DictReader(args.profiles.open(newline="")))
    manifest = json.loads(args.archive_manifest.read_text())
    targets = [summarize(rows, n) for n in TARGETS]
    result = {
        "schema_version": 1,
        "work_package": "S3",
        "status": "qualified_with_terrain_surface_limit",
        "source_archive": {
            "assignment_id": manifest["assignment_id"],
            "archive_sha256": manifest["archive_sha256"],
            "archive_size_bytes": manifest["archive_size_bytes"],
            "recovery_verification": manifest["independent_retrieval"],
        },
        "profile_source": {
            "path": str(args.profiles),
            "row_count": len(rows),
            "roads_with_profiles": len({r["road_name"] for r in rows}),
            "sampling": "approximately 1 m along EPSG:26919 Maine E911 centerlines",
            "vertical_reference": "NAVD88; source terrain metadata retains Geoid18 context",
            "source_precedence": {"2": "NOAA 2022-2023", "1": "USGS 2020", "0": "NoData"},
        },
        "target_roads": targets,
        "qualification": {
            "reproducible": True,
            "independent_of_extension_viii_calculation": True,
            "pavement_specific_gate": "not closed",
            "reason": "centerline terrain raster sampling cannot resolve pavement crown, curb, driveway, or roadway drainage elevations",
            "next_defensible_method": "obtain owner-approved roadway survey or authoritative pavement/curb point data, then compare against this centerline terrain baseline",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
