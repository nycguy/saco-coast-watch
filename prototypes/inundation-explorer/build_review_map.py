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
LEVELS=tuple(i/48 for i in range(528,721,2))
layers={}
ponding={}
terrain={}
import base64
import zlib
with rasterio.open(DEM) as ds:
    z=ds.read(1,masked=True)
    valid=~np.ma.getmaskarray(z)&np.isfinite(z.data)
    # Census TIGER area-water polygons, including coastal water; fail closed on incomplete query.
    import tempfile
    import fiona
    url="https://www2.census.gov/geo/tiger/TIGER2025/AREAWATER/tl_2025_23031_areawater.zip"
    response=requests.get(url,timeout=120)
    response.raise_for_status()
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/"water.zip"
        archive.write_bytes(response.content)
        with fiona.open("zip://"+str(archive)) as source:
            geoms=[(transform_geom(source.crs,ds.crs,f["geometry"]),1) for f in source if f["geometry"]]
        watermask=rasterize(geoms,out_shape=z.shape,transform=ds.transform,fill=0,dtype="uint8").astype(bool)
    if not watermask.any():raise RuntimeError("Water mask empty")
    valid &= ~watermask
    print("Permanent water excluded cells",int(watermask.sum()),flush=True)
    x,y=transform("EPSG:4326",ds.crs,[SEED[0]],[SEED[1]])
    row,col=ds.index(x[0],y[0])
    # Quantized centimetre terrain for interactive point inspection; nodata sentinel.
    q=np.where(valid,np.rint(z.data*100),-32768).astype("<i2")
    terrain={"width":ds.width,"height":ds.height,"bounds":list(ds.bounds),"crs":str(ds.crs),"data":base64.b64encode(zlib.compress(q.tobytes(),9)).decode("ascii")}
    for ft in LEVELS:
        wet=valid&(z.data<=ft*0.3048)
        features=[]
        for geom,value in shapes(wet.astype("uint8"),mask=wet,transform=ds.transform):
            if value!=1:continue
            geo=transform_geom(ds.crs,"EPSG:4326",geom)
            features.append({"type":"Feature","properties":{"level_ft":ft},"geometry":geo})
        key=str(round(ft*48))
        (ROOT/f"land-{key}.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},separators=(",",":")))
        layers[key]=f"land-{key}.geojson"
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
let active, isolated, selected=14.5, requestId=0;
const raw=atob(terrain.data), bytes=new Uint8Array(raw.length);
for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
let elevations;
new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer().then(buffer=>{elevations=new DataView(buffer)}).catch(()=>{document.getElementById('notice').textContent+=' Elevation inspection unavailable on this browser.'});
proj4.defs('EPSG:26919','+proj=utm +zone=19 +datum=NAD83 +units=m +no_defs');
map.on('click',e=>{
 if(!elevations)return;
 const [x,y]=proj4('EPSG:4326',terrain.crs,[e.latlng.lng,e.latlng.lat]);
 const [l,b,r,t]=terrain.bounds;
 const col=Math.floor((x-l)/(r-l)*terrain.width), row=Math.floor((t-y)/(t-b)*terrain.height);
 if(col<0||row<0||col>=terrain.width||row>=terrain.height)return;
 const cm=elevations.getInt16(2*(row*terrain.width+col),true);
 if(cm===-32768)return;
 const ft=cm/100/0.3048;
 L.popup().setLatLng(e.latlng).setContent('DEM elevation: '+ft.toFixed(2)+' ft (datum provisional)<br>Selected surface minus terrain: '+((selected-ft)*12).toFixed(1)+' in (not predicted depth)').openOn(map);
});
async function show(level){
 selected=level;
 const id=++requestId;
 document.getElementById('level').textContent=level.toFixed(4)+' ft';
 try{
 const response=await fetch(data[String(Math.round(level*48))]);
 if(!response.ok)throw Error('Layer unavailable');
 const geo=await response.json();
 if(id!==requestId)return;
 if(active)map.removeLayer(active);
 active=L.geoJSON(geo,{style:{color:'#0056b3',weight:1,fillColor:'#1597ed',fillOpacity:0.45}}).addTo(map);
 }catch(err){if(id===requestId){if(active)map.removeLayer(active);document.getElementById('level').textContent+=' (layer unavailable)';}}
}
const holder=document.getElementById('buttons');
const slider=document.createElement('input');slider.type='range';slider.min=528;slider.max=720;slider.step=2;slider.value=696;slider.style.width='95%';slider.oninput=()=>show(Number(slider.value)/48);holder.appendChild(slider);
[11,12,13,14,15].forEach(k=>{const b=document.createElement('button');b.textContent=k+' ft';b.onclick=()=>{slider.value=Math.round(k*48);show(k)};holder.appendChild(b)});
show(14.5);
</script></body></html>"""
dest=ROOT/"ferry-beach-PRELIMINARY-review.html"
dest.write_text(html.replace("__DATA__",json.dumps(layers,separators=(",",":"))).replace("__PONDING__",json.dumps(ponding,separators=(",",":"))).replace("__TERRAIN__",json.dumps(terrain,separators=(",",":"))))
print("Review HTML:",dest,"bytes",dest.stat().st_size)
