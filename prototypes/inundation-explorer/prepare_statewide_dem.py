#!/usr/bin/env python3
"""Acquire 1m bare-earth NAVD88 DEM from Maine's statewide ImageServer.
Source is a statewide 2025 seamless mosaic, not necessarily 2022-only.
Fail closed on resolution, coverage, service errors or metadata mismatches.
"""
import json
from pathlib import Path
import requests
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
SERVICE="https://gis.maine.gov/image/rest/services/DEM/Maine_Elevation_DEM_Statewide/ImageServer"
OUT=Path(__file__).with_name("output")
CONFIG=Path(__file__).with_name("config.json")
def study_bbox():
    return tuple(json.loads(CONFIG.read_text())["study_area"]["bbox_wgs84"])
def main():
    bbox = study_bbox()
    OUT.mkdir(parents=True,exist_ok=True)
    session=requests.Session()
    meta=session.get(SERVICE,params={"f":"json"},timeout=60)
    meta.raise_for_status()
    info=meta.json()
    if "error" in info: raise RuntimeError(str(info["error"]))
    if info.get("pixelSizeX",0)>1.01 or info.get("pixelSizeY",0)>1.01:
        raise RuntimeError("Source is not 1m DEM")
    x0,y0,x1,y1=transform_bounds("EPSG:4326","EPSG:26919",*bbox)
    # Align the requested extent to 1m pixel boundaries.
    import math
    x0,y0,x1,y1=math.floor(x0),math.floor(y0),math.ceil(x1),math.ceil(y1)
    width,height=x1-x0,y1-y0
    if width>4100 or height>4100: raise RuntimeError("AOI exceeds image export limits")
    params={"f":"json","bbox":f"{x0},{y0},{x1},{y1}","bboxSR":26919,
            "imageSR":26919,"size":f"{width},{height}","format":"tiff",
            "pixelType":"F32","interpolation":"+RSP_NearestNeighbor","noData":-9999}
    resp=session.get(SERVICE+"/exportImage",params=params,timeout=120)
    resp.raise_for_status()
    result=resp.json()
    if "error" in result or not result.get("href"):
        raise RuntimeError("ImageServer export failed: "+str(result)[:600])
    tif=session.get(result["href"],timeout=180)
    tif.raise_for_status()
    dest=OUT/"ferry-beach-statewide-1m-dem-navd88-metres.tif"
    dest.write_bytes(tif.content)
    with rasterio.open(dest) as ds:
        if ds.crs is None or ds.crs.to_epsg()!=26919: raise RuntimeError("Unexpected DEM CRS")
        if ds.count!=1 or abs(ds.res[0]-1)>0.01 or abs(ds.res[1]-1)>0.01:
            raise RuntimeError("Unexpected DEM resolution or bands")
        arr=ds.read(1,masked=True)
        good=arr.compressed()
        if good.size < arr.size*0.3: raise RuntimeError("Insufficient valid terrain coverage")
        if not np.isfinite(good).all(): raise RuntimeError("Nonfinite DEM samples")
        summary={"source":SERVICE,"source_collection":"2025 Maine seamless 1m 3DEP mosaic",
            "requested_bbox_wgs84":bbox,"bounds_utm19n":[x0,y0,x1,y1],
            "crs":"EPSG:26919","vertical_units":"metres","vertical_datum":"NAVD88",
            "width":ds.width,"height":ds.height,"valid_fraction":round(good.size/arr.size,4),
            "min_m":float(good.min()),"max_m":float(good.max()),
            "status":"acquired_unreviewed","source_metadata":info.get("description","")[:500]}
    (OUT/"provenance.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
