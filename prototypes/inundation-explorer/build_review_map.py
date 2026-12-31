#!/usr/bin/env python3
"""Create a self-contained preliminary visual review HTML, never publish to Pages."""
import json
import requests
from rasterio.features import rasterize
from shapely.geometry import box
from shapely.ops import unary_union
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.warp import transform, transform_geom
from scipy.ndimage import label
from shapely.geometry import shape, mapping

ROOT=Path("prototypes/inundation-explorer/output")
DEM=ROOT/"ferry-beach-statewide-1m-dem-navd88-metres.tif"
SEED=(-70.374,43.480)
LEVELS=(13.5,14.0,14.5,15.0)
layers={}
ponding={}
terrain={}
import base64
with rasterio.open(DEM) as ds:
    z=ds.read(1,masked=True)
    valid=~np.ma.getmaskarray(z)&np.isfinite(z.data)
    # Census TIGER area-water polygons, including coastal water; fail closed on incomplete query.
    url="https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydrography/MapServer/0/query"
    bounds=ds.bounds
    params={"where":"1=1","geometry":f"{bounds.left},{bounds.bottom},{bounds.right},{bounds.top}","geometryType":"esriGeometryEnvelope","inSR":26919,"outSR":26919,"spatialRel":"esriSpatialRelIntersects","outFields":"*","returnGeometry":"true","f":"geojson"}
    response=requests.get(url,params=params,timeout=120)
    response.raise_for_status()
    water=response.json()
    if water.get("type")!="FeatureCollection" or not water.get("features") or water.get("exceededTransferLimit"):raise RuntimeError("Water mask unavailable or incomplete")
    watermask=rasterize([(f["geometry"],1) for f in water["features"] if f.get("geometry")],out_shape=z.shape,transform=ds.transform,fill=0,dtype="uint8").astype(bool)
    if not watermask.any():raise RuntimeError("Water mask empty")
    valid &= ~watermask
    print("Permanent water excluded cells",int(watermask.sum()),flush=True)
    x,y=transform("EPSG:4326",ds.crs,[SEED[0]],[SEED[1]])
    row,col=ds.index(x[0],y[0])
    # Quantized centimetre terrain for interactive point inspection; nodata sentinel.
    q=np.where(valid,np.rint(z.data*100),-32768).astype("<i2")
    terrain={"width":ds.width,"height":ds.height,"bounds":list(ds.bounds),"crs":str(ds.crs),"data":base64.b64encode(q.tobytes()).decode("ascii")}
    for ft in LEVELS:
        wet=valid&(z.data<=ft*0.3048)
        features=[]
        for geom,value in shapes(wet.astype("uint8"),mask=wet,transform=ds.transform):
            if value!=1:continue
            geo=transform_geom(ds.crs,"EPSG:4326",geom)
            features.append({"type":"Feature","properties":{"level_ft":ft},"geometry":geo})
        layers[str(ft)]={"type":"FeatureCollection","features":features}
        print(ft,"low land cells",int(wet.sum()),"polygons",len(features),flush=True)

html="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ferry Beach preliminary inundation review</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>html,body{margin:0;height:100%;font:15px system-ui}header{background:#18354c;color:white;padding:12px}#map{height:calc(100dvh - 205px);min-height:280px}section{padding:10px}button{padding:9px;margin:3px;font:inherit}button[aria-pressed=true]{background:#18354c;color:white}#notice{background:#fff0ce;padding:7px;font-size:13px}</style></head><body>
<header><strong>Ferry Beach: preliminary inundation review</strong><div>Not validated, not a flood forecast, public preliminary review only</div></header>
<section><div>Select water elevation (feet NAVD88): <span id="level"></span></div><div id="buttons"></div>
<div id="notice">Static low-land elevation screening only. Existing mapped water excluded. No flow or connectivity assumptions. Map layers require internet access.</div></section>
<div id="map"></div><section style="font-size:12px">Blue: land below selected water elevation, regardless of water source. Not a flood forecast. Imagery © Esri and contributors.</section>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><script src="https://cdn.jsdelivr.net/npm/proj4@2.11.0/dist/proj4.js"></script><script>
const data=__DATA__; const ponding=__PONDING__; const terrain=__TERRAIN__;
const map=L.map('map').setView([43.482,-70.388],15);
const streets=L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'});
const aerial=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19,attribution:'Imagery © Esri'});
aerial.addTo(map);L.control.layers({'Aerial':aerial,'Streets':streets}).addTo(map);
let active, isolated, selected=14.5;
const raw=atob(terrain.data), bytes=new Uint8Array(raw.length);
for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
const elevations=new DataView(bytes.buffer);
proj4.defs('EPSG:26919','+proj=utm +zone=19 +datum=NAD83 +units=m +no_defs');
map.on('click',e=>{
 const [x,y]=proj4('EPSG:4326',terrain.crs,[e.latlng.lng,e.latlng.lat]);
 const [l,b,r,t]=terrain.bounds;
 const col=Math.floor((x-l)/(r-l)*terrain.width), row=Math.floor((t-y)/(t-b)*terrain.height);
 if(col<0||row<0||col>=terrain.width||row>=terrain.height)return;
 const cm=elevations.getInt16(2*(row*terrain.width+col),true);
 if(cm===-32768)return;
 const ft=cm/100/0.3048;
 L.popup().setLatLng(e.latlng).setContent('DEM elevation: '+ft.toFixed(2)+' ft (datum provisional)<br>Selected surface minus terrain: '+((selected-ft)*12).toFixed(1)+' in (not predicted depth)').openOn(map);
});
function show(level){
 selected=level;
 if(active)map.removeLayer(active); if(isolated)map.removeLayer(isolated);
 active=L.geoJSON(data[Number.isInteger(level)?level.toFixed(1):String(level)],{style:{color:'#0056b3',weight:1,fillColor:'#1597ed',fillOpacity:0.36}}).addTo(map);
 document.getElementById('level').textContent=level;
 document.querySelectorAll('[data-level]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.level)===level)));
}
const holder=document.getElementById('buttons');
Object.keys(data).forEach(k=>{const b=document.createElement('button');b.textContent=k+' ft';b.dataset.level=k;b.onclick=()=>show(Number(k));holder.appendChild(b)});
show(14.5);
</script></body></html>"""
dest=ROOT/"ferry-beach-PRELIMINARY-review.html"
dest.write_text(html.replace("__DATA__",json.dumps(layers,separators=(",",":"))).replace("__PONDING__",json.dumps(ponding,separators=(",",":"))).replace("__TERRAIN__",json.dumps(terrain,separators=(",",":"))))
print("Review HTML:",dest,"bytes",dest.stat().st_size)
