#!/usr/bin/env python3
"""Build the bounded Saco Pilot 01 research AOIs from public source features.

The primary polygon follows the actual Maine E911 Pond Avenue geometry, the
actual Maine coastline and Saco River shoreline segments, and the actual
Landing Road geometry. Short connectors are explicit extensions because the
named road segments do not form a closed boundary by themselves.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box, mapping, shape
from shapely.ops import unary_union
from pyproj import Transformer


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original"
OUT = ROOT / "processed" / "aoi"
CHARTS = ROOT / "charts"


def feature_collection(features: list[dict]) -> dict:
    return {
        "type": "FeatureCollection",
        "name": "Saco Pilot 01",
        "crs": {"type": "name", "properties": {"name": "EPSG:26919"}},
        "features": features,
    }


def named_feature(geometry, properties: dict) -> dict:
    return {"type": "Feature", "geometry": mapping(geometry), "properties": properties}


def road_lines() -> dict[str, list[LineString]]:
    data = json.loads((ORIGINAL / "saco-pilot-01-boundary-roads.geojson").read_text())
    result: dict[str, list[LineString]] = {"Pond Avenue": [], "Landing Road": [], "Bay Avenue": []}
    for feature in data["features"]:
        name = feature["properties"].get("ST_FULLNAME")
        if name in result:
            geometry = shape(feature["geometry"])
            result[name].extend(list(geometry.geoms) if geometry.geom_type == "MultiLineString" else [geometry])
    return result


def coastline_lines() -> tuple[LineString, LineString]:
    data = json.loads((ORIGINAL / "aoi-coastline.geojson").read_text())
    collection = shape(data["features"][0]["geometry"])
    parts = list(collection.geoms)
    # These components are selected by their known source geometry, not by a
    # hypothetical flood level: component 251 is the Atlantic edge and 228 is
    # the Saco River shoreline near the pilot.
    ocean = next(part for part in parts if part.bounds[0] < 388100 < part.bounds[2] and part.bounds[1] < 4814455 < part.bounds[3] and len(part.coords) == 125)
    river = next(part for part in parts if part.bounds[0] < 387600 < part.bounds[2] and part.bounds[1] < 4813164 < part.bounds[3] and len(part.coords) == 523)
    return ocean, river


def build_primary() -> tuple[Polygon, dict[str, LineString]]:
    roads = road_lines()
    pond = roads["Pond Avenue"][0]
    pond_coords = list(pond.coords)
    pond_west, pond_east = pond_coords[0], pond_coords[-1]
    landing = roads["Landing Road"][0]
    landing_coords = list(landing.coords)
    landing_south = landing_coords[0]
    landing_north_index = max(range(len(landing_coords)), key=lambda i: landing_coords[i][1])
    landing_north = landing_coords[landing_north_index]
    ocean, river = coastline_lines()
    ocean_coords = list(ocean.coords)
    river_coords = list(river.coords)
    ocean_start = ocean_coords[110]
    ocean_end_index = 124
    ocean_edge = LineString(ocean_coords[110 : ocean_end_index + 1])
    river_edge = LineString(river_coords[:46])
    if ocean_edge.coords[0] != ocean_start:
        raise AssertionError("unexpected coastline component ordering")
    ring = [
        pond_west,
        *pond_coords[1:],
        ocean_start,
        *list(ocean_edge.coords)[1:],
        *list(river_edge.coords)[1:],
        landing_south,
        *landing_coords[1 : landing_north_index + 1],
        pond_west,
    ]
    primary = Polygon(ring)
    if not primary.is_valid:
        primary = primary.buffer(0)
    if primary.geom_type != "Polygon" or primary.area <= 0:
        raise ValueError(f"primary AOI construction failed: {primary.geom_type}")
    return primary, {
        "pond_avenue": pond,
        "landing_road": landing,
        "ocean_coastline": ocean_edge,
        "saco_river_shoreline": river_edge,
    }


def reference_features() -> dict:
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:26919", always_xy=True)
    stations = [
        ("NOAA 8418606 Camp Ellis", -70.38170, 43.46170, "NOAA historic tide station"),
        ("USGS 432742070225401 Camp Ellis", -70.38170, 43.46170, "USGS radar gage; feet above NAVD88"),
    ]
    features = []
    for name, lon, lat, role in stations:
        x, y = transformer.transform(lon, lat)
        features.append(named_feature(Point(x, y), {"name": name, "role": role, "source": "published station coordinates"}))
    footprints = [
        ("USGS 2020 South Coastal 1 m footprint", box(381000, 4810000, 390006, 4820000), "USGS 2020 source footprint"),
        ("NOAA 2022-2023 local tile envelope", box(385000, 4805000, 395000, 4820000), "NOAA topobathy tile envelope"),
    ]
    for name, geometry, role in footprints:
        features.append(named_feature(geometry, {"name": name, "role": role, "source": "acquisition manifest"}))
    return feature_collection(features)


def make_reference_map(primary: Polygon, domain: Polygon, lines: dict[str, LineString], references: dict) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 8), dpi=160)
    for geometry, color, width, style, label in [
        (domain.boundary, "#7b8794", 1.0, "--", "Computational domain"),
        (primary.boundary, "#c0392b", 2.2, "-", "Saco Pilot 01 primary AOI"),
    ]:
        x, y = geometry.xy
        ax.plot(x, y, color=color, linewidth=width, linestyle=style, label=label)
    for name, line in lines.items():
        x, y = line.xy
        display_name = {"pond_avenue": "Pond Avenue", "landing_road": "Landing Road", "ocean_coastline": "Atlantic coastline", "saco_river_shoreline": "Saco River shoreline"}.get(name, name)
        ax.plot(x, y, linewidth=1.2, label=display_name)
        midpoint = len(x) // 2
        ax.text(x[midpoint], y[midpoint], display_name, fontsize=7)
    for feature in references["features"]:
        geometry = shape(feature["geometry"])
        properties = feature["properties"]
        if geometry.geom_type == "Point":
            x, y = geometry.x, geometry.y
            ax.plot(x, y, marker="*", markersize=8, color="#6a1b9a")
            ax.text(x, y, properties["name"], fontsize=6)
        elif geometry.geom_type == "Polygon":
            x, y = geometry.exterior.xy
            ax.plot(x, y, color="#52677b", linewidth=.8, linestyle=":")
    ax.set_aspect("equal")
    ax.set_xlabel("Easting, EPSG:26919")
    ax.set_ylabel("Northing, EPSG:26919")
    ax.set_title("SacoCast Saco Pilot 01 AOI reference geometry")
    ax.grid(alpha=0.25)
    ax.legend(loc="upper right", fontsize=7)
    fig.tight_layout()
    fig.savefig(CHARTS / "saco-pilot-01-aoi-reference.png")
    plt.close(fig)


def run() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    primary, lines = build_primary()
    domain = primary.buffer(5000, resolution=32)
    primary_properties = {
        "aoi_id": "SACO_PILOT_01_PRIMARY",
        "name": "Saco Pilot 01 primary AOI",
        "crs": "EPSG:26919",
        "vertical_reference": "horizontal AOI only; no vertical datum implied",
        "north_boundary": "Pond Avenue, Maine E911 geometry with short connector to coastline",
        "west_boundary": "Landing Road, Maine E911 geometry with explicit extensions to Pond Avenue and river shoreline",
        "south_boundary": "Saco River shoreline component from Maine Coastline service; extends south of Bay Avenue",
        "east_boundary": "Maine Coastline service Atlantic shoreline",
        "bay_avenue_role": "interior geographic reference, not a boundary",
        "geometry_method": "source shoreline and road segments plus explicit closure connectors",
        "source_urls": [
            "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/Maine_E911_Roads_Feature/FeatureServer/0",
            "https://services1.arcgis.com/0EOqWPtpCmgQr2ay/ArcGIS/rest/services/Maine_Coastline/FeatureServer/1",
        ],
    }
    domain_properties = {
        "aoi_id": "SACO_PILOT_01_COMPUTATIONAL_DOMAIN",
        "name": "Saco Pilot 01 extended computational domain",
        "crs": "EPSG:26919",
        "construction": "5,000 m metric buffer around the primary AOI",
        "purpose": "retain surrounding terrain, both river banks, jetties and offshore boundary context before clipping analyses",
        "boundary_interpretation": "analysis extent, not an impermeable hydraulic barrier",
    }
    (OUT / "saco-pilot-01-primary-aoi.geojson").write_text(json.dumps(feature_collection([named_feature(primary, primary_properties)]), indent=2) + "\n")
    (OUT / "saco-pilot-01-computational-domain.geojson").write_text(json.dumps(feature_collection([named_feature(domain, domain_properties)]), indent=2) + "\n")
    references = reference_features()
    (OUT / "saco-pilot-01-reference-features.geojson").write_text(json.dumps(references, indent=2) + "\n")
    metadata = {
        "schema_version": 1,
        "aoi_id": "SACO_PILOT_01",
        "primary": {"path": "processed/aoi/saco-pilot-01-primary-aoi.geojson", "area_m2": primary.area, "area_km2": primary.area / 1_000_000, "bounds_m": primary.bounds},
        "computational_domain": {"path": "processed/aoi/saco-pilot-01-computational-domain.geojson", "area_m2": domain.area, "area_km2": domain.area / 1_000_000, "bounds_m": domain.bounds},
        "source_geometry": {name: {"length_m": line.length, "bounds_m": line.bounds} for name, line in lines.items()},
        "boundary_connectors": 3,
        "status": "research geometry; not a legal boundary and not a production flood-mask boundary",
    }
    (OUT / "saco-pilot-01-aoi-metadata.json").write_text(json.dumps(metadata, indent=2, default=list) + "\n")
    make_reference_map(primary, domain, lines, references)
    return metadata


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=list))
