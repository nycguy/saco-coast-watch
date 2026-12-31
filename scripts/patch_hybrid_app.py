#!/usr/bin/env python3
"""Patch the standalone map to sample the generated hybrid terrain assets."""
from pathlib import Path


CLICK = """map.on('click',async e=>{
 if(!elevations){if(depthProbeEnabled)L.popup().setLatLng(e.latlng).setContent('Terrain data is still loading.').openOn(map);return}
 const [x,y]=proj4('EPSG:4326',terrain.crs,[e.latlng.lng,e.latlng.lat]);
 const sample=await sampleTerrain(x,y);
 if(sample===null){if(depthProbeEnabled)L.popup().setLatLng(e.latlng).setContent('No terrain data is available at this location.').openOn(map);return}
 const ft=sample.cm/100/0.3048;
 const depthFt=selected-ft;
 const depthText=depthFt>0?'Screening water depth: '+depthFt.toFixed(2)+' ft ('+(depthFt*12).toFixed(1)+' in)':'No screening inundation at this location';
 const detail=depthFt>0?'':'<br>Terrain is '+Math.abs(depthFt).toFixed(2)+' ft above the selected surface';
 const content=depthProbeEnabled?'Selected water elevation: '+formatElevation(selected)+' NAVD88<br>DEM elevation: '+ft.toFixed(2)+' ft ('+sample.source+')<br><strong>'+depthText+'</strong>'+detail+'<br><small>Static terrain comparison, not predicted flood depth.</small>':'DEM elevation: '+ft.toFixed(2)+' ft ('+sample.source+')<br>Selected surface minus terrain: '+(depthFt*12).toFixed(1)+' in (not predicted depth)';
 L.popup().setLatLng(e.latlng).setContent(content).openOn(map);
});
"""

HELPERS = """\nconst hybridGrids=new Map();
let hybridSpec=null;
fetch('hybrid-terrain.json').then(r=>{if(!r.ok)throw Error('hybrid terrain metadata');return r.json()}).then(v=>{hybridSpec=v}).catch(()=>{sourceStatus.textContent+=' High-resolution terrain unavailable; using the 1 m fallback.'});
async function loadHybridGrid(name){
 if(hybridGrids.has(name))return hybridGrids.get(name);
 const p=hybridSpec?.[name]; if(!p)return null;
 try{
  const response=await fetch(p.file); if(!response.ok)throw Error(name);
  const compressed=await response.arrayBuffer();
  const buffer=await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
  const grid={...p,values:new DataView(buffer)}; hybridGrids.set(name,grid); return grid;
 }catch(_){return null}
}
function lineXAtY(y){
 const line=hybridSpec?.east_of_seaside?.line_utm||[]; if(!line.length)return null;
 if(y<=line[0][1])return line[0][0]; if(y>=line[line.length-1][1])return line[line.length-1][0];
 for(let i=1;i<line.length;i++){if(y<=line[i][1]){const a=line[i-1],b=line[i],t=(y-a[1])/(b[1]-a[1]);return a[0]+t*(b[0]-a[0])}}
 return line[line.length-1][0];
}
function baseTerrainAt(x,y){
 const [l,b,r,t]=terrain.bounds,col=Math.floor((x-l)/(r-l)*terrain.width),row=Math.floor((t-y)/(t-b)*terrain.height);
 if(col<0||row<0||col>=terrain.width||row>=terrain.height)return null;
 const cm=elevations.getInt16(2*(row*terrain.width+col),true); return cm===-32768?null:{cm,source:'1 m fallback DEM'};
}
async function sampleTerrain(x,y){
 const fallback=baseTerrainAt(x,y); if(!hybridSpec)return fallback;
 let name=null;
 const hb=hybridSpec.house_patch?.bounds;
 if(hb&&x>=hb[0]&&x<=hb[2]&&y>=hb[1]&&y<=hb[3])name='house_patch';
 else if(hybridSpec.east_of_seaside?.bounds&&x>=hybridSpec.east_of_seaside.bounds[0]&&x<=hybridSpec.east_of_seaside.bounds[2]&&y>=hybridSpec.east_of_seaside.bounds[1]&&y<=hybridSpec.east_of_seaside.bounds[3]&&x>(lineXAtY(y)??Infinity))name='east_of_seaside';
 const grid=name?await loadHybridGrid(name):null;
 if(!grid)return fallback;
 const [l,b,r,t]=grid.bounds,col=Math.floor((x-l)/(r-l)*grid.width),row=Math.floor((t-y)/(t-b)*grid.height);
 if(col<0||row<0||col>=grid.width||row>=grid.height)return fallback;
 const cm=grid.values.getInt16(2*(row*grid.width+col),true); return cm===-32768?fallback:{cm,source:name==='house_patch'?'25 cm native LiDAR':'50 cm native LiDAR'};
}
"""


def patch(path: Path) -> None:
    text = path.read_text()
    if "sampleTerrain(x,y)" in text:
        return
    click_start = text.index("map.on('click',e=>{")
    click_end = text.index("map.on('mousemove'", click_start)
    text = text[:click_start] + CLICK + text[click_end:]
    marker = "let elevations, depthProbeEnabled=false, depthTool, depthCrosshair;"
    if marker not in text:
        raise ValueError("terrain state marker not found")
    text = text.replace(marker, marker + HELPERS, 1)
    path.write_text(text)


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--index", type=Path, default=Path("index.html"))
    patch(ap.parse_args().index)
