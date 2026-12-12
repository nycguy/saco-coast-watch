#!/usr/bin/env python3
"""Reproduce the bounded Saco Bay geospatial acquisition.

The script deliberately downloads only the bounded research fixtures used by
this handoff. It does not request statewide point clouds or alter production
data. Raw source files remain separate from derived products.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "original"

NCEI_BAGS = {
    "W00587_MB_4m_MLLW_1of2.bag": (
        "https://data.ngdc.noaa.gov/platforms/ocean/nos/coast/W00001-W02000/"
        "W00587/BAG/W00587_MB_4m_MLLW_1of2.bag"
    ),
    "W00589_MB_4m_MLLW_1of2.bag": (
        "https://data.ngdc.noaa.gov/platforms/ocean/nos/coast/W00001-W02000/"
        "W00589/BAG/W00589_MB_4m_MLLW_1of2.bag"
    ),
}

USGS_CROP_SOURCE = (
    "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/"
    "ME_SouthCoastal_2020_A20/TIFF/"
    "USGS_1M_19_x38y482_ME_SouthCoastal_2020_A20.tif"
)

NOAA_TILES = [
    "2022_385000e_4815000n_dem.tif",
    "2022_385000e_4820000n_dem.tif",
    "2022_390000e_4810000n_dem.tif",
    "2022_390000e_4815000n_dem.tif",
]
NOAA_TILE_ROOT = (
    "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/"
    "NGS_CoastalMaine_Topobathy_2022_10422/block03_01/"
)

USACE_TILES = {
    "2014_NAE_SacoRiver_ME_12_BareEarth_1mGrid.tif":
        "saco_river/2014_NAE_SacoRiver_ME_12_BareEarth_1mGrid.tif",
    "2014_NAE_SacoRiver_ME_13_BareEarth_1mGrid.tif":
        "saco_river/2014_NAE_SacoRiver_ME_13_BareEarth_1mGrid.tif",
    "2014_NAE_SacoRiver_ME_43070d4b_BareEarth_1mGrid.tif":
        "saco_river/2014_NAE_SacoRiver_ME_43070d4b_BareEarth_1mGrid.tif",
    "2014_NAE_SacoRiver_ME_43070d4c_BareEarth_1mGrid.tif":
        "saco_river/2014_NAE_SacoRiver_ME_43070d4c_BareEarth_1mGrid.tif",
    "2014_NAE_ScarboroughRiver_ME_14_BareEarth_1mGrid.tif":
        "scarborough_river/2014_NAE_ScarboroughRiver_ME_14_BareEarth_1mGrid.tif",
    "2014_NAE_ScarboroughRiver_ME_15_BareEarth_1mGrid.tif":
        "scarborough_river/2014_NAE_ScarboroughRiver_ME_15_BareEarth_1mGrid.tif",
}

MGS_QUERY = "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/" \
    "MGS_NSS_Bathymetric_Elevation/FeatureServer/0/query"
ROADS_QUERY = "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/" \
    "Maine_E911_Roads_Feature/FeatureServer/0/query"
COASTLINE_QUERY = "https://services1.arcgis.com/0EOqWPtpCmgQr2ay/ArcGIS/rest/services/" \
    "Maine_Coastline/FeatureServer/1/query"
HYDROGRAPHY_QUERY = "https://services9.arcgis.com/EGheeB0VDT6EarZv/ArcGIS/rest/services/" \
    "Maine_Data/FeatureServer/2/query"
FOCUS_ROAD_NAMES = [
    "Camp Ellis Avenue", "Eastern Avenue", "Ferry Road", "Ferry Lane",
    "Dune Avenue", "Bay Avenue", "West Avenue", "Shore Avenue",
    "Ocean Park Road", "Hills Beach Road", "Fortunes Rocks Road",
    "East Grand Avenue", "West Grand Avenue", "Main Street", "Town Landing",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response:
        destination.write_bytes(response.read())


def query_json(url: str, params: dict[str, str], destination: Path) -> None:
    query_url = f"{url}?{urllib.parse.urlencode(params)}"
    download(query_url, destination)


def run() -> dict[str, object]:
    RAW.joinpath("maine-dem").mkdir(parents=True, exist_ok=True)
    RAW.joinpath("noaa-usace-2014").mkdir(parents=True, exist_ok=True)
    RAW.joinpath("mgs-nss").mkdir(parents=True, exist_ok=True)
    RAW.joinpath("bathymetry").mkdir(parents=True, exist_ok=True)
    RAW.joinpath("roads").mkdir(parents=True, exist_ok=True)

    crop = RAW / "maine-dem/USGS_1M_SacoBay_2020_A20_crop.tif"
    if not crop.exists():
        subprocess.run(
            [
                "gdal_translate", "-of", "COG", "-co", "COMPRESS=DEFLATE",
                "-co", "PREDICTOR=3", "-co", "BIGTIFF=IF_SAFER",
                "-projwin", "381000", "4820000", "390006", "4810000",
                f"/vsicurl/{USGS_CROP_SOURCE}", str(crop),
            ],
            check=True,
        )

    for filename in NOAA_TILES:
        destination = RAW / "noaa-usace-2014" / filename
        if not destination.exists():
            download(NOAA_TILE_ROOT + filename, destination)

    for filename, relative_url in USACE_TILES.items():
        destination = RAW / "noaa-usace-2014" / filename
        if not destination.exists():
            download(
                "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/"
                "USACE_Maine_DEM_2014_9296/" + relative_url,
                destination,
            )

    for filename, url in NCEI_BAGS.items():
        destination = RAW / "bathymetry" / filename
        if not destination.exists():
            download(url, destination)

    common_fields = (
        "OBJECTID,Point,Beach_Name,Date_Time,Easting,Northing,Latitude,"
        "Longitude,Elev_m_NAVD,SurveyGroupName"
    )
    for name in ("Camp Ellis", "Saco", "Old Orchard Beach", "Pine Point", "Scarborough Marsh"):
        filename = name.lower().replace(" ", "-") + ".geojson"
        destination = RAW / "mgs-nss" / filename
        if not destination.exists():
            query_json(
                MGS_QUERY,
                {
                    "where": f"Beach_Name = '{name}'",
                    "outFields": common_fields,
                    "returnGeometry": "true",
                    "outSR": "4326",
                    "f": "geojson",
                    "resultRecordCount": "2000",
                },
                destination,
            )

    road_destination = RAW / "roads/maine-e911-saco-bay-roads.geojson"
    if not road_destination.exists():
        query_json(
            ROADS_QUERY,
            {
                "where": "1=1",
                "geometry": "381000,4810000,400000,4825000",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "26919",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "OBJECTID,ST_FULLNAME,STREETNAME,RDNAME,TOWN,DATEUPDATE,SOURCE_OF_DATA",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "2000",
            },
            road_destination,
        )

    focus_destination = RAW / "roads/maine-e911-focus-roads.geojson"
    if not focus_destination.exists():
        names = ",".join(f"'{name}'" for name in FOCUS_ROAD_NAMES)
        query_json(
            ROADS_QUERY,
            {
                "where": f"ST_FULLNAME IN ({names})",
                "geometry": "381000,4809000,400000,4826000",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "26919",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "OBJECTID,ST_FULLNAME,STREETNAME,RDNAME,TOWN,DATEUPDATE,SOURCE_OF_DATA",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "2000",
            },
            focus_destination,
        )

    pilot_road_destination = RAW / "saco-pilot-01-roads.geojson"
    if not pilot_road_destination.exists():
        query_json(
            ROADS_QUERY,
            {
                "where": "TOWN='Saco'",
                "geometry": "387450,4813000,388650,4814550",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "26919",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "OBJECTID,ST_FULLNAME,RDNAME,TOWN,DATEUPDATE,SOURCE_OF_DATA",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "2000",
            },
            pilot_road_destination,
        )

    boundary_road_destination = RAW / "saco-pilot-01-boundary-roads.geojson"
    if not boundary_road_destination.exists():
        query_json(
            ROADS_QUERY,
            {
                "where": "TOWN='Saco' AND ST_FULLNAME IN ('Pond Avenue','Landing Road','Bay Avenue')",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "100",
            },
            boundary_road_destination,
        )

    coastline_destination = RAW / "aoi-coastline.geojson"
    if not coastline_destination.exists():
        query_json(
            COASTLINE_QUERY,
            {
                "where": "1=1",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "2000",
            },
            coastline_destination,
        )

    hydro_destination = RAW / "maine-hydrography.geojson"
    if not hydro_destination.exists():
        query_json(
            HYDROGRAPHY_QUERY,
            {
                "where": "1=1",
                "geometry": "-70.45,43.40,-70.20,43.55",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "4326",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "26919",
                "f": "geojson",
                "resultRecordCount": "2000",
            },
            hydro_destination,
        )

    files = []
    for path in sorted(RAW.rglob("*")):
        if path.is_file():
            files.append({
                "path": str(path.relative_to(ROOT)),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })
    manifest = {
        "schema_version": 1,
        "created_by": "scripts/acquire_geospatial_sources.py",
        "study_area": "bounded Saco Bay research extent; not statewide acquisition",
        "sources": {
            "usgs_south_coastal_2020": USGS_CROP_SOURCE,
            "noaa_ngs_topobathy_2022": NOAA_TILE_ROOT,
            "noaa_usace_2014": "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/USACE_Maine_DEM_2014_9296/",
            "mgs_nss": MGS_QUERY,
            "maine_e911": ROADS_QUERY,
            "pilot01_boundary_roads": ROADS_QUERY,
            "pilot01_coastline": COASTLINE_QUERY,
            "pilot01_hydrography": HYDROGRAPHY_QUERY,
        },
        "files": files,
    }
    destination = ROOT / "metadata/acquisition-manifest.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.parse_args()
    result = run()
    print(json.dumps({"file_count": len(result["files"]), "manifest": "metadata/acquisition-manifest.json"}))
