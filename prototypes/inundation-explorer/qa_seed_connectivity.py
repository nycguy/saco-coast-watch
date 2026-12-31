#!/usr/bin/env python3
"""Non-public QA of 1m DEM and provisional coastal water seed."""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform
from scipy.ndimage import label
DEM=Path("prototypes/inundation-explorer/output/ferry-beach-statewide-1m-dem-navd88-metres.tif")
OUT=DEM.parent/"seed-connectivity-qa.json"
SEED=(-70.374,43.480)
LEVELS=[13.5,14.0,14.5,15.0]
with rasterio.open(DEM) as ds:
    z=ds.read(1,masked=True)
    valid=~np.ma.getmaskarray(z)&np.isfinite(z.data)
    xs,ys=transform("EPSG:4326",ds.crs,[SEED[0]],[SEED[1]])
    row,col=ds.index(xs[0],ys[0])
    if not (0<=row<ds.height and 0<=col<ds.width):raise SystemExit("Seed outside DEM")
    results=[]
    for ft in LEVELS:
        wet=valid&(z.data<=ft*.3048)
        components,n=label(wet,structure=np.array([[0,1,0],[1,1,1],[0,1,0]],dtype=np.uint8))
        k=int(components[row,col])
        if k==0:raise SystemExit(f"Seed dry at {ft} ft")
        connected=components==k
        # Coastal-connected mask reaching outer raster edges is expected,
        # but not evidence that interior roads or properties flood.
        edge=bool(connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())
        results.append({"level_ft_navd88":ft,"wet_cells":int(wet.sum()),
            "connected_cells":int(connected.sum()),"connected_fraction":round(float(connected.sum()/valid.sum()),5),
            "components":int(n),"touches_boundary":edge})
    report={"status":"review_required_not_for_publication","seed_lonlat":SEED,
        "seed_elevation_m":float(z.data[row,col]),"seed_pixel":[row,col],
        "dem_dimensions":[ds.width,ds.height],"valid_cells":int(valid.sum()),
        "levels":results,"limitations":"No verified shoreline or road/parcel exposure validation. Ocean cells dominate total area; fraction is not property flood extent."}
    OUT.write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
