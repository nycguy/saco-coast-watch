#!/usr/bin/env python3
"""Build the compact terrain manifest consumed by the explorer.
Input is a JSON document containing an aligned elevation grid in metres and a
boolean permanent-water mask. The script emits one manifest, not 97 GeoJSON
files. It is intentionally source-agnostic: acquisition and scientific source
verification happen before this step.
"""
import argparse
import json
from pathlib import Path
def validate_grid(doc):
    grid = doc.get("grid")
    if not isinstance(grid, dict):
        raise ValueError("input requires a grid object")
    width = int(grid.get("width", 0))
    height = int(grid.get("height", 0))
    elevations = grid.get("elevations_m")
    water = grid.get("permanent_water_mask")
    if width <= 0 or height <= 0:
        raise ValueError("grid dimensions must be positive")
    if not isinstance(elevations, list) or len(elevations) != width * height:
        raise ValueError("elevations_m must match width * height")
    if not isinstance(water, list) or len(water) != width * height:
        raise ValueError("permanent_water_mask must match width * height")
    if any(not isinstance(value, (int, float)) for value in elevations):
        raise ValueError("elevations_m must contain numbers")
    if any(not isinstance(value, bool) for value in water):
        raise ValueError("permanent_water_mask must contain booleans")
    if len(doc.get("bbox_wgs84", [])) != 4:
        raise ValueError("bbox_wgs84 must contain west, south, east, north")
    return {
        "width": width,
        "height": height,
        "bbox_wgs84": doc["bbox_wgs84"],
        "elevations_m": elevations,
        "permanent_water_mask": water,
        "nodata": grid.get("nodata", -32768),
    }
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="JSON grid exported from a verified terrain source")
    parser.add_argument("--output", required=True, help="terrain-manifest.json destination")
    parser.add_argument("--revision", required=True)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    source = json.loads(Path(args.input).read_text())
    grid = validate_grid(source)
    manifest = {
        "schema_version": 1,
        "status": "validated_source_pending_independent_review",
        "revision": args.revision,
        "source": args.source,
        "vertical_datum": source.get("vertical_datum", "NAVD88"),
        "units": source.get("units", "metres"),
        "bbox_wgs84": source["bbox_wgs84"],
        "grid": grid,
        "overlays": source.get("overlays", {
            "buildings": None,
            "parcels": None,
            "subject_property_id": None,
        }),
        "limitations": [
            "Static elevation screening only.",
            "Permanent mapped water is excluded; ocean connectivity is not required.",
            "Road crown, gutter, catch-basin, driveway and hydraulic-barrier elevations are not inferred from bare-earth terrain.",
        ],
    }
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, indent=2) + "\n")
    print("Wrote compact terrain manifest:", destination)
    print("Grid cells:", grid["width"] * grid["height"])
if __name__ == "__main__":
    main()
