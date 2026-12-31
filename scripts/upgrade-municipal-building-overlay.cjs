const fs = require('fs');

const path = process.argv[2] || 'index.html';
let html = fs.readFileSync(path, 'utf8');

function replaceOnce(from, to, label) {
  if (!html.includes(from)) throw new Error(`Could not find ${label}`);
  html = html.replace(from, to);
}

replaceOnce(
  '<title>Ferry Beach and Camp Ellis preliminary inundation review</title>',
  '<title>Ferry Beach and Camp Ellis preliminary inundation review — improved buildings</title>',
  'title'
);
replaceOnce(
  '<style>html,body{margin:0;height:100%;font:15px system-ui}header{background:#18354c;color:white;padding:12px}#map{height:calc(100dvh - 205px);min-height:280px}section{padding:10px}button{padding:9px;margin:3px;font:inherit}button[aria-pressed=true]{background:#18354c;color:white}#notice{background:#fff0ce;padding:7px;font-size:13px}</style>',
  '<style>html,body{margin:0;height:100%;font:15px system-ui,sans-serif;color:#17212b}header{background:#18354c;color:white;padding:12px}#map{height:calc(100dvh - 246px);min-height:280px}section{padding:10px}button,select{padding:9px;margin:3px;font:inherit}button[aria-pressed=true]{background:#18354c;color:white}#notice{background:#fff0ce;padding:7px;font-size:13px;line-height:1.35}#sourceStatus{background:#e8f1f8;padding:7px;font-size:13px;line-height:1.35}.leaflet-control-layers{font-size:13px}.leaflet-control-layers-overlays label{display:block;margin:3px 0}@media(max-width:600px){header{font-size:14px;padding:10px}section{padding:7px}#map{height:calc(100dvh - 258px);min-height:250px}.leaflet-control-layers{max-width:220px;font-size:12px}button,select{min-height:42px}}</style>',
  'style'
);
replaceOnce(
  '<strong>Ferry Beach and Camp Ellis: preliminary inundation review</strong>',
  '<strong>Ferry Beach and Camp Ellis: preliminary inundation review</strong>',
  'header'
);
replaceOnce(
  '<div id="notice">Static low-land elevation screening only. Existing mapped water excluded. No flow or connectivity assumptions. Map layers require internet access.</div>',
  '<div id="notice">Static low-land elevation screening only. Existing mapped water excluded. No flow or connectivity assumptions. Map layers require internet access.</div><div id="sourceStatus">Building display: Maine ESCB footprints are active while the public Saco AxisGIS candidate is checked for usable geometry.</div>',
  'status block'
);
replaceOnce(
  'Blue: land below selected water elevation, regardless of water source. Not a flood forecast. Imagery © Esri and contributors.',
  'Blue: land below selected water elevation, regardless of water source. Buildings: Maine ESCB Contributor FeatureServer 25, styled with a filled outline for contrast; Saco parcels: public ArcGIS parcel layer. Saco AxisGIS/CAI Technologies was tested as a municipal candidate and is used only if its public image export contains visible building geometry. Not a flood forecast. Imagery © Esri and contributors.',
  'attribution'
);
replaceOnce(
  "const buildings=L.geoJSON(null,{pane:'buildingPane',interactive:false,style:{color:'#242424',weight:2,fill:false}});",
  "const buildings=L.geoJSON(null,{pane:'buildingPane',interactive:false,style:{color:'#3b2412',weight:1.3,fillColor:'#f6c453',fillOpacity:0.68}});",
  'building style'
);
replaceOnce(
  "const parcels=L.geoJSON(null,{pane:'parcelPane',interactive:false,style:{color:'#eeeeee',weight:1,fill:false}});",
  "const parcels=L.geoJSON(null,{pane:'parcelPane',interactive:false,style:{color:'#d7dce1',weight:1,fill:false,dashArray:'3 4'}});",
  'parcel style'
);
replaceOnce(
  "L.control.layers({'Aerial':aerial,'Streets':streets},{'Buildings (Maine ESCB)':buildings,'Parcels (Saco GIS)':parcels}).addTo(map);",
  "const layerControl=L.control.layers({'Aerial':aerial,'Streets':streets},{'Buildings (ESCB; municipal fallback)':buildings,'Parcels (Saco GIS)':parcels}).addTo(map);",
  'layer control'
);
replaceOnce(
  "for(const [name,layer] of [['buildings',buildings],['parcels',parcels]])fetch(name+'.geojson').then(r=>{if(!r.ok)throw Error(name);return r.json()}).then(g=>layer.addData(g)).catch(()=>{document.getElementById('notice').textContent+=' '+name+' unavailable.'});",
  "const sourceStatus=document.getElementById('sourceStatus');\n+fetch('buildings.geojson').then(r=>{if(!r.ok)throw Error('buildings');return r.json()}).then(g=>{buildings.addData(g);sourceStatus.textContent='Active building display: Maine ESCB footprints (automatic fallback for the tested municipal service). Toggle it in Layers; gold fill and dark outline distinguish buildings from parcels and blue inundation shading.'}).catch(()=>{sourceStatus.textContent='Building data unavailable; the map remains usable, but no building overlay could be loaded.'});\n+fetch('parcels.geojson').then(r=>{if(!r.ok)throw Error('parcels');return r.json()}).then(g=>parcels.addData(g)).catch(()=>{document.getElementById('notice').textContent+=' Parcels unavailable.'});\n+\n+// Probe the supported public AxisGIS export without allowing a failed or blank image to affect the map.\n+const axisMapServer='https://utility.arcgis.com/usrsvcs/servers/e06a64b153ee4cf28048e6b35159bf1f/rest/services/SacoME/SacoMEAnnotation/MapServer';\n+function axisBbox(){const b=map.getBounds(), f=20037508.34/180, y=lat=>Math.log(Math.tan((90+lat)*Math.PI/360))/(Math.PI/180)*f;return [b.getWest()*f,y(b.getSouth()),b.getEast()*f,y(b.getNorth())].map(v=>v.toFixed(2)).join(',')}\n+function probeAxisGIS(){return new Promise(resolve=>{const image=new Image();image.crossOrigin='anonymous';image.onload=()=>{try{const canvas=document.createElement('canvas');canvas.width=image.naturalWidth;canvas.height=image.naturalHeight;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);const pixels=ctx.getImageData(0,0,canvas.width,canvas.height).data;let visible=false;for(let i=3;i<pixels.length;i+=4){if(pixels[i]>20){visible=true;break}}if(visible){const overlay=L.imageOverlay(image.src,map.getBounds(),{pane:'municipalPane',opacity:.7,interactive:false});layerControl.addOverlay(overlay,'Saco AxisGIS municipal image');overlay.addTo(map);sourceStatus.textContent='Active building display: Saco AxisGIS municipal image export, with Maine ESCB retained as the fallback.';resolve(true)}else{sourceStatus.textContent='Saco AxisGIS public export returned no visible building geometry in the current view; Maine ESCB footprints remain active as the automatic fallback.';resolve(false)}}catch(e){sourceStatus.textContent='Saco AxisGIS export could not be inspected in-browser; Maine ESCB footprints remain active as the automatic fallback.';resolve(false)}};image.onerror=()=>{sourceStatus.textContent='Saco AxisGIS service unavailable; Maine ESCB footprints remain active as the automatic fallback.';resolve(false)};image.src=axisMapServer+'/export?bbox='+encodeURIComponent(axisBbox())+'&size=512,512&imageSR=3857&bboxSR=3857&format=png32&transparent=true&layers=show:27&f=image'}).catch(()=>false)}\n+probeAxisGIS();",
  'layer loading and municipal fallback'
);
replaceOnce(
  "map.createPane('buildingPane');map.getPane('buildingPane').style.zIndex=460;map.getPane('buildingPane').style.pointerEvents='none';",
  "map.createPane('buildingPane');map.getPane('buildingPane').style.zIndex=460;map.getPane('buildingPane').style.pointerEvents='none';map.createPane('municipalPane');map.getPane('municipalPane').style.zIndex=470;map.getPane('municipalPane').style.pointerEvents='none';",
  'building panes'
);

html = html.replace(/\n\+/g, '\n');
fs.writeFileSync(path, html);
console.log(`Updated ${path} (${html.length} bytes)`);
