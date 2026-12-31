#!/usr/bin/env python3
"""Acquire relevant USGS 2022 South Central Maine 1m DEM tiles from public S3.
This is a bounded acquisition step, NOT a published flood model.
Review AOI coordinates and source coverage before using the result.
"""
import json
import os
import re
import mgrs
from pathlib import Path
from urllib.parse import urljoin
import xml.etree.ElementTree as ET
import requests
import rasterio
from rasterio.windows import from_bounds, transform as window_transform
from rasterio.merge import merge
from rasterio.warp import transform_bounds
BUCKET = "https://prd-tnm.s3.amazonaws.com/"
PREFIX = "StagedProducts/Elevation/OPR/Projects/ME_SouthCentral_B22/ME_SouthCentral_1_B22/TIFF/"
CONFIG = Path(__file__).with_name("config.json")
def study_bbox():
    config = json.loads(CONFIG.read_text())
    return tuple(config["study_area"]["bbox_wgs84"])
OUT = Path(__file__).with_name("output")
def main():
    bbox = study_bbox()
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    keys = []
    token = None
    while True:
        params = {"list-type":"2","prefix":PREFIX,"max-keys":"1000"}
        if token: params["continuation-token"] = token
        resp = s.get(BUCKET, params=params, timeout=45)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        ns = {"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
        keys.extend(n.text for n in root.findall(".//s:Contents/s:Key", ns) if n.text and n.text.lower().endswith((".tif",".tiff")))
        token_el = root.find("s:NextContinuationToken", ns)
        token = token_el.text if token_el is not None else None
        if not token: break
    if not keys: raise RuntimeError("No GeoTIFF tiles returned; inspect USGS source endpoint")
    print("Candidate tiles:",len(keys), "sample keys:", keys[:12], flush=True)
    # OPR filenames encode UTM 19N kilometre tile origins (e.g. 19TCH387815).
    # Filter by projected AOI before making expensive remote GeoTIFF header requests.
    from rasterio.warp import transform_bounds
    west, south, east, north = transform_bounds("EPSG:4326", "EPSG:26919", *bbox)
    pad_m = 2500  # conservative padding for tile overlap
    selected=[]
    failures=0
    candidates=[]
    nearest=[]
    converter = mgrs.MGRS()
    for key in keys:
        match = re.search(r"19T[A-Z]{2}(\d{3})(\d{3})\.tif$", key, re.I)
        if not match: continue
        mgrs_ref = match.group(0).removesuffix(".tif")
        try:
            zone, hemisphere, x, y = converter.MGRSToUTM(mgrs_ref)
        except Exception as ex:
            print("Invalid MGRS tile:",mgrs_ref,str(ex)[:120],flush=True)
            continue
        if zone != 19 or hemisphere != "N": continue
        dx = max(west-x, 0, x-east)
        dy = max(south-y, 0, y-north)
        nearest.append((round((dx*dx+dy*dy)**0.5),key.rsplit("/",1)[-1],round(x),round(y)))
        if west-pad_m <= x <= east+pad_m and south-pad_m <= y <= north+pad_m:
            candidates.append(key)
    print("Projected AOI UTM19N:",(west,south,east,north),"tile key suffix sample:",[k.rsplit("/",1)[-1] for k in keys[-12:]],flush=True)
    print("Nearest decoded tiles (distance metres, filename, UTM x/y):",sorted(nearest)[:15],flush=True)
    print("Spatially filtered candidate tiles:",len(candidates),"sample:",candidates[:8],flush=True)
    if not candidates:
        raise RuntimeError("USGS project tile collection has no matching coverage for Ferry Beach. Do not fabricate DEM; use statewide 1m image service or TNM spatial product query.")
    for key in candidates:
        url = urljoin(BUCKET, key)
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
                with rasterio.open("/vsicurl/"+url) as src:
                    bounds = transform_bounds("EPSG:4326", src.crs, *bbox)
                    b=src.bounds
                    if b.right > bounds[0] and b.left < bounds[2] and b.top > bounds[1] and b.bottom < bounds[3]:
                        selected.append(url)
        except Exception as ex:
            failures += 1
            if failures <= 10: print("Tile header inaccessible:",key,str(ex)[:220],flush=True)
    if not selected:
        raise RuntimeError(f"No intersecting DEM among {len(candidates)} spatially selected tiles; {failures} inaccessible. Check grid naming and AOI.")
    print("Selected tiles:",len(selected))
    datasets=[]
    try:
        for url in selected: datasets.append(rasterio.open("/vsicurl/"+url))
        crs=datasets[0].crs
        if any(ds.crs != crs for ds in datasets): raise RuntimeError("Mixed horizontal CRS")
        bounds=transform_bounds("EPSG:4326",crs,*bbox)
        mosaic,affine=merge(datasets,bounds=bounds)
        profile=datasets[0].profile.copy()
        profile.update(driver="GTiff",height=mosaic.shape[1],width=mosaic.shape[2],transform=affine,count=1,compress="deflate")
        dest=OUT/"ferry-beach-2022-dem-navd88-metres.tif"
        with rasterio.open(dest,"w",**profile) as dst:dst.write(mosaic)
        (OUT/"provenance.json").write_text(json.dumps({"source":"USGS ME_SouthCentral_1_B22 TIFF","urls":selected,"bbox_wgs84":bbox,"vertical_units":"metres","vertical_datum":"NAVD88 GEOID18 (per source metadata)","status":"unreviewed acquisition"},indent=2))
        print("Saved:",dest)
    finally:
        for ds in datasets: ds.close()
if __name__=="__main__": main()
