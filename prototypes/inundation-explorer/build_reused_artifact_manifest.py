#!/usr/bin/env python3
"""Build a compact manifest over the existing preliminary review artifacts.

The source branch contains one GeoJSON layer for each half-inch scenario.  This
manifest keeps those immutable artifacts addressable without copying or
maintaining 97 layers in the application branch.  It is a reuse adapter, not a
scientific source qualification: provenance and accuracy remain explicit
gates in the manifest and UI.
"""

import argparse
import json
from pathlib import Path


ARTIFACT_COMMIT = "0a0540a2059ffc0d8661dee56d0c089f60605fe8"
ARTIFACT_BRANCH = "inundation-review-public"
RAW_ROOT = (
    "https://raw.githubusercontent.com/nycguy/saco-coast-watch/"
    f"{ARTIFACT_COMMIT}/"
)


def scenario_layers():
    return [
        {
            "index": index,
            "water_surface_ft_navd88": 11 + index * 0.5 / 12,
            "layer_key": str(528 + index * 2),
            "url": f"{RAW_ROOT}land-{528 + index * 2}.geojson",
        }
        for index in range(97)
    ]


def build_manifest():
    return {
        "schema_version": 2,
        "status": "reused_preliminary_artifacts",
        "revision": ARTIFACT_COMMIT,
        "source": {
            "kind": "reused_generated_threshold_layers",
            "branch": ARTIFACT_BRANCH,
            "commit": ARTIFACT_COMMIT,
            "url": f"https://github.com/nycguy/saco-coast-watch/tree/{ARTIFACT_COMMIT}",
            "description": (
                "Existing review artifacts generated from a Maine statewide 1 m "
                "NAVD88 DEM candidate; not independently source-qualified."
            ),
        },
        "compact_grid": {
            "url": "./terrain-grid.json",
            "status": "acquired_ogis_2025_mosaic_processed_partial_overlap",
            "resolution_m": 8,
            "source_resolution_m": 1,
            "coverage_bbox_wgs84": [-70.4056394, 43.469564, -70.3694543, 43.4954169],
            "artifact_id": "18297055642",
            "note": "Optional compact candidate built from an existing acquired OGIS artifact. The default renderer remains the full-coverage threshold fallback until the compact source covers the expanded study area and passes independent review.",
        },
        "multiresolution": {
            "status": "point_cloud_blocked_no_native_products_emitted",
            "policy": "Use 1 m terrain for overview, 50 cm for intermediate zoom and 25 cm for detailed inspection only when point-cloud-derived COG tiles and quality rasters pass validation.",
            "selection": "zoom-driven tile selection with extent-limited requests; do not create 97 full-resolution GeoJSON layers",
            "overview_1m": {"url_template": None, "source": "existing OGIS raster fallback", "point_cloud_derived": False},
            "intermediate_50cm": {"url_template": None, "source": "not generated; classified point cloud unavailable", "point_cloud_derived": False},
            "detail_25cm": {"url_template": None, "source": "not generated; classified point cloud unavailable", "point_cloud_derived": False},
            "quality_layers": {"point_count": None, "nearest_ground_distance": None, "interpolation_distance": None, "unsupported_mask": None},
            "processing_manifest": "./pointcloud-terrain-manifest.json",
        },
        "vertical_datum": "NAVD88",
        "units": "feet in scenario layers; source terrain units unverified",
        "bbox_wgs84": [-70.410, 43.459, -70.368, 43.495],
        "scenario_layers": scenario_layers(),
        "permanent_water_exclusion": {
            "status": "inherited_unverified",
            "source": "US Census TIGER/Line AREAWATER 2025, York County FIPS 23031",
            "method": "Inherited from the prior review generator; independent retrieval and spatial QA remain open.",
            "ocean_connectivity_required": False,
        },
        "overlays": {
            "buildings": {
                "url": f"{RAW_ROOT}buildings.geojson",
                "feature_count_observed": 1255,
                "status": "reused_preliminary_artifact",
                "source": "Maine ESCB building footprints; rights and vintage require qualification.",
            },
            "parcels": {
                "url": f"{RAW_ROOT}parcels.geojson",
                "feature_count_observed": 1282,
                "status": "reused_preliminary_artifact",
                "source": "Public Saco parcel service; parcel identity and subject-property authorization remain open.",
            },
            "subject_property_id": None,
            "road_profiles_acquired": {
                "url": "./road-profiles-acquired.geojson",
                "status": "acquired_dem_profiles_partial_overlap",
                "note": "Optional bare-earth terrain profiles; not pavement or drainage survey evidence.",
            },
        },
        "terrain_qualification": {
            "source_candidate": "Maine OGIS Elevation DEM Statewide ImageServer / USGS 3DEP-derived Maine LiDAR products",
            "service_url": "https://gis.maine.gov/image/rest/services/DEM/Maine_Elevation_DEM_Statewide/ImageServer",
            "resolution_m": 1,
            "horizontal_crs": "EPSG:26919",
            "acquisition_date": None,
            "accuracy": None,
            "original_point_cloud": {
                "status": "not_verified",
                "source": None,
            },
            "release_gate": "blocked_until_source_metadata_and_independent_review",
        },
        "limitations": [
            "The reused layers are preliminary generated artifacts, not an independently qualified terrain source.",
            "Acquisition date, stated vertical accuracy and original classified point-cloud availability are unknown.",
            "Permanent-water exclusion is inherited and not independently re-queried in this environment.",
            "Road crown, gutter, catch-basin and driveway elevations are not established by these layers.",
            "This product is static elevation screening, not flood forecasting or a property-depth guarantee.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(build_manifest(), indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "scenarios": 97, "revision": ARTIFACT_COMMIT}))


if __name__ == "__main__":
    main()
