#!/usr/bin/env python3
"""Locate sudden coastal connectivity transitions, for private scientific QA."""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform
from scipy.ndimage import label
DEM=Path("prototypes/inundation-explorer/output/ferry-beach-statewide-1m-dem-navd88-metres.tif")
SEED=(-70.374,43.480)
out=DEM.parent/"connectivity-thresholds-qa.json"
with rasterio.open(DEM) as ds:
    z=ds.read(1,masked=True)
    valid=~np.ma.getmaskarray(z)&np.isfinite(z.data)
    xs,ys=transform("EPSG:4326",ds.crs,[SEED[0]],[SEED[1]])
    row,col=ds.index(xs[0],ys[0])
    structure=np.array([[0,1,0],[1,1,1],[0,1,0]],dtype=np.uint8)
    records=[]
    for i in range(61):
        ft=13.0+i*0.05
        wet=valid&(z.data<=ft*.3048)
        comps,n=label(wet,structure=structure)
        k=int(comps[row,col])
        count=int((comps==k).sum()) if k else 0
        records.append({"ft_navd88":round(ft,3),"connected_cells":count,"component_count":int(n)})
    for i,r in enumerate(records):
        r["new_connected_cells"]=r["connected_cells"]-records[i-1]["connected_cells"] if i else 0
    largest=sorted(records[1:],key=lambda r:r["new_connected_cells"],reverse=True)[:10]
    report={"status":"private_review_only","seed_lonlat":SEED,"step_ft":0.05,
        "largest_connectivity_jumps":largest,"series":records,
        "caution":"Connectivity transitions do not validate physical flow, shoreline location, or property flooding."}
    out.write_text(json.dumps(report,indent=2))
    print("Largest connectivity jumps:",json.dumps(largest))
