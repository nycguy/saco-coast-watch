#!/usr/bin/env python3
"""Build the three explicit Saco Pilot 01 Phase III geographic domains.

The Phase II polygon is retained as the land exposure area.  Phase III adds a
separate land-and-water pilot AOI: an approximately 1 km eastward nearshore
swath based on the actual Maine coastline component plus a bounded Saco River
mouth corridor.  The 5 km computational domain is an analysis extent, not a
hydraulic wall.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import rasterio
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon, box, mapping, shape
from shapely.ops import unary_union

try:
    from scripts.build_saco_pilot_aoi import build_primary
except ModuleNotFoundError:
    from build_saco_pilot_aoi import build_primary


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original"
OUT = ROOT / "processed" / "aoi"
CHARTS = ROOT / "charts"
CRS = "EPSG:26919"
OFFSHORE_WIDTH_M = 1_000.0
RIVER_CORRIDOR_HALF_WIDTH_M = 300.0
DOMAIN_BUFFER_M = 5_000.0


def fc(features: list[dict], name: str = "Saco Pilot 01 Phase III domains") -> dict:
    return {
        "type": "FeatureCollection",
        "name": name,
        "crs": {"type": "name", "properties": {"name": CRS}},
        "features": features,
    }


def feature(geometry, properties: dict) -> dict:
    return {"type": "Feature", "geometry": mapping(geometry), "properties": properties}


def source_lines() -> tuple[LineString, LineString]:
    _, phase2_lines = build_primary()
    return phase2_lines["ocean_coastline"], phase2_lines["saco_river_shoreline"]


def offshore_swath(coastline: LineString, width_m: float) -> Polygon:
    """Construct a bounded eastward swath from the actual coastline line.

    The local Pilot 01 shoreline runs predominantly north-south.  A translated
    easting edge is more reproducible here than a generic buffer, which would
    add an equal-width land-side strip and overstate the water area.
    """

    coords = list(coastline.coords)
    shifted = [(x + width_m, y) for x, y in coords]
    polygon = Polygon(coords + list(reversed(shifted)))
    if not polygon.is_valid:
        polygon = polygon.buffer(0)
    if polygon.geom_type != "Polygon":
        raise ValueError(f"offshore swath construction failed: {polygon.geom_type}")
    return polygon


def raster_footprint(path: Path) -> tuple[Polygon, str]:
    with rasterio.open(path) as src:
        bounds = src.bounds
        source_crs = src.crs
        if source_crs is None:
            raise ValueError(f"missing CRS: {path}")
        epsg = source_crs.to_epsg()
        if epsg == 26919:
            return box(bounds.left, bounds.bottom, bounds.right, bounds.top), str(source_crs)
        transformer = Transformer.from_crs(source_crs, CRS, always_xy=True)
        corners = [
            transformer.transform(bounds.left, bounds.bottom),
            transformer.transform(bounds.left, bounds.top),
            transformer.transform(bounds.right, bounds.top),
            transformer.transform(bounds.right, bounds.bottom),
        ]
        return Polygon(corners), str(source_crs)


def coverage_summary(land_exposure, primary, domain) -> dict:
    terrain_path = ROOT / "processed" / "native" / "saco-pilot-01-terrain-1m-collar.tif"
    terrain_fp, terrain_crs = raster_footprint(terrain_path)
    bathy = []
    for path in sorted((ORIGINAL / "bathymetry").glob("*.bag")):
        fp, source_crs = raster_footprint(path)
        bathy.append({
            "file": str(path.relative_to(ROOT)),
            "source_crs": source_crs,
            "bounds_m_epsg26919": list(fp.bounds),
            "intersects_primary_land_water": fp.intersects(primary),
            "intersects_computational_domain": fp.intersects(domain),
            "overlap_primary_m2": fp.intersection(primary).area,
            "overlap_domain_m2": fp.intersection(domain).area,
        })
    mgs_points = []
    for path in sorted((ORIGINAL / "mgs-nss").glob("*.geojson")):
        data = json.loads(path.read_text())
        count_primary = 0
        count_domain = 0
        for item in data.get("features", []):
            properties = item.get("properties", {})
            if properties.get("Easting") is not None and properties.get("Northing") is not None:
                geometry = Point(float(properties["Easting"]), float(properties["Northing"]))
            else:
                geometry = shape(item["geometry"])
            if geometry.geom_type != "Point":
                continue
            if primary.contains(geometry):
                count_primary += 1
            if domain.contains(geometry):
                count_domain += 1
        mgs_points.append({
            "file": str(path.relative_to(ROOT)),
            "points_in_primary_land_water": count_primary,
            "points_in_computational_domain": count_domain,
        })
    return {
        "terrain_collar": {
            "file": str(terrain_path.relative_to(ROOT)),
            "source_crs": terrain_crs,
            "collar_area_m2": terrain_fp.area,
            "overlap_land_exposure_m2": terrain_fp.intersection(land_exposure).area,
            "overlap_primary_land_water_m2": terrain_fp.intersection(primary).area,
            "overlap_computational_domain_m2": terrain_fp.intersection(domain).area,
            "coverage_fraction_of_primary_land_water": terrain_fp.intersection(primary).area / primary.area,
            "coverage_fraction_of_computational_domain": terrain_fp.intersection(domain).area / domain.area,
        },
        "bathymetry": bathy,
        "mgs_nearshore_point_extracts": mgs_points,
    }


def build() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    land_exposure, lines = build_primary()
    ocean_line, river_line = source_lines()
    ocean_water = offshore_swath(ocean_line, OFFSHORE_WIDTH_M)
    river_water = river_line.buffer(RIVER_CORRIDOR_HALF_WIDTH_M, cap_style=2).difference(land_exposure)
    primary = unary_union([land_exposure, ocean_water, river_water])
    if not primary.is_valid:
        primary = primary.buffer(0)
    domain = primary.buffer(DOMAIN_BUFFER_M, resolution=32)

    land_properties = {
        "aoi_id": "SACO_PILOT_01_LAND_EXPOSURE",
        "name": "Saco Pilot 01 land exposure analysis area",
        "role": "roads, terrain, buildings and access exposure summaries",
        "version": "phase3-v1; preserves Phase II land-oriented polygon",
        "boundary_basis": "Maine E911 Pond Avenue and Landing Road plus actual coastline and Saco River shoreline components",
        "bay_avenue_role": "interior reference only; not a boundary",
    }
    primary_properties = {
        "aoi_id": "SACO_PILOT_01_PRIMARY_LAND_WATER",
        "name": "Saco Pilot 01 primary land-and-water pilot AOI",
        "role": "land exposure plus bounded nearshore and river-mouth research scope",
        "version": "phase3-v1",
        "offshore_width_m": OFFSHORE_WIDTH_M,
        "river_corridor_half_width_m": RIVER_CORRIDOR_HALF_WIDTH_M,
        "water_geometry_method": "actual Phase II coastline and river lines; eastward offshore swath and bounded river corridor",
        "water_boundary_limitation": "research geometry; not a surveyed hydrographic boundary or legal shoreline",
    }
    domain_properties = {
        "aoi_id": "SACO_PILOT_01_COMPUTATIONAL_DOMAIN",
        "name": "Saco Pilot 01 extended computational domain",
        "version": "phase3-v1",
        "construction": f"{DOMAIN_BUFFER_M:.0f} m metric buffer around primary land-and-water AOI",
        "boundary_interpretation": "analysis extent, not an impermeable hydraulic boundary",
        "coverage_warning": "native terrain and local bathymetry do not cover this complete domain",
    }
    phase2_archive = OUT / "saco-pilot-01-phase2-land-aoi.geojson"
    phase2_current = OUT / "saco-pilot-01-primary-aoi.geojson"
    if phase2_current.exists() and not phase2_archive.exists():
        shutil.copyfile(phase2_current, phase2_archive)
    (OUT / "saco-pilot-01-land-exposure-area.geojson").write_text(json.dumps(fc([feature(land_exposure, land_properties)], "Saco Pilot 01 land exposure area"), indent=2) + "\n")
    (OUT / "saco-pilot-01-primary-aoi.geojson").write_text(json.dumps(fc([feature(primary, primary_properties)], "Saco Pilot 01 primary land-and-water AOI"), indent=2) + "\n")
    (OUT / "saco-pilot-01-computational-domain.geojson").write_text(json.dumps(fc([feature(domain, domain_properties)], "Saco Pilot 01 computational domain"), indent=2) + "\n")

    coverage = coverage_summary(land_exposure, primary, domain)
    metadata = {
        "schema_version": 2,
        "aoi_id": "SACO_PILOT_01",
        "crs": CRS,
        "vertical_reference": "horizontal geometries only; no vertical datum implied",
        "land_exposure": {"path": "processed/aoi/saco-pilot-01-land-exposure-area.geojson", "area_m2": land_exposure.area, "area_km2": land_exposure.area / 1e6, "bounds_m": list(land_exposure.bounds)},
        "primary_land_water": {"path": "processed/aoi/saco-pilot-01-primary-aoi.geojson", "area_m2": primary.area, "area_km2": primary.area / 1e6, "water_area_derived_m2": primary.difference(land_exposure).area, "water_area_method": "primary geometry minus land exposure geometry", "bounds_m": list(primary.bounds)},
        "computational_domain": {"path": "processed/aoi/saco-pilot-01-computational-domain.geojson", "area_m2": domain.area, "area_km2": domain.area / 1e6, "bounds_m": list(domain.bounds)},
        "source_geometry": {name: {"length_m": geometry.length, "bounds_m": list(geometry.bounds)} for name, geometry in lines.items()},
        "coverage": coverage,
        "version_history": [{"version": "phase2-v1", "land_geometry": "processed/aoi/saco-pilot-01-primary-aoi.geojson", "note": "land-oriented geometry only"}, {"version": "phase3-v1", "land_geometry": "saco-pilot-01-land-exposure-area.geojson", "primary_land_water": "saco-pilot-01-primary-aoi.geojson", "computational_domain": "saco-pilot-01-computational-domain.geojson"}],
        "status": "research geometry; not a legal boundary and not a production flood-mask boundary",
    }
    (OUT / "saco-pilot-01-aoi-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

    fig, ax = plt.subplots(figsize=(11, 8), dpi=160)
    def plot_boundary(geometry, color, width, style, label):
        parts = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
        first = True
        for part in parts:
            x, y = part.exterior.xy
            ax.plot(x, y, color=color, linewidth=width, linestyle=style, label=label if first else None)
            first = False
    for geometry, color, width, style, label in [(domain, "#7b8794", 1.0, "--", "5 km computational domain"), (primary, "#1167a8", 1.5, "-", "primary land-and-water AOI"), (land_exposure, "#c0392b", 2.2, "-", "land exposure area")]:
        plot_boundary(geometry, color, width, style, label)
    for name, geometry in lines.items():
        x, y = geometry.xy
        ax.plot(x, y, color="#52677b", linewidth=.8, alpha=.8)
    ax.set_aspect("equal")
    ax.set_xlabel("Easting, EPSG:26919")
    ax.set_ylabel("Northing, EPSG:26919")
    ax.set_title("SacoCast Phase III Saco Pilot 01 nested domains")
    ax.grid(alpha=.25)
    ax.legend(loc="upper right", fontsize=7)
    fig.tight_layout()
    fig.savefig(CHARTS / "saco-pilot-01-phase3-nested-domains.png")
    plt.close(fig)
    return metadata


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
