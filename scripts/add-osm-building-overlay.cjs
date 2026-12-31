const fs = require('fs');

const path = process.argv[2] || 'index.html';
let html = fs.readFileSync(path, 'utf8');

function replaceOnce(from, to, label) {
  if (!html.includes(from)) throw new Error(`Could not find ${label}`);
  html = html.replace(from, to);
}

replaceOnce(
  "map.createPane('buildingPane');map.getPane('buildingPane').style.zIndex=460;map.getPane('buildingPane').style.pointerEvents='none';map.createPane('municipalPane');map.getPane('municipalPane').style.zIndex=470;map.getPane('municipalPane').style.pointerEvents='none';",
  "map.createPane('buildingPane');map.getPane('buildingPane').style.zIndex=460;map.getPane('buildingPane').style.pointerEvents='none';map.createPane('osmBuildingPane');map.getPane('osmBuildingPane').style.zIndex=465;map.getPane('osmBuildingPane').style.pointerEvents='none';map.createPane('municipalPane');map.getPane('municipalPane').style.zIndex=470;map.getPane('municipalPane').style.pointerEvents='none';",
  'building panes'
);
replaceOnce(
  "const buildings=L.geoJSON(null,{pane:'buildingPane',interactive:false,style:{color:'#3b2412',weight:1.3,fillColor:'#f6c453',fillOpacity:0.68}});",
  "const buildings=L.geoJSON(null,{pane:'buildingPane',interactive:false,style:{color:'#3b2412',weight:1.3,fillColor:'#f6c453',fillOpacity:0.68}});\n+const osmBuildings=L.geoJSON(null,{pane:'osmBuildingPane',interactive:false,style:{color:'#b34700',weight:1.4,fillColor:'#ff9d4d',fillOpacity:0.52}});",
  'OSM layer'
);
replaceOnce(
  "const layerControl=L.control.layers({'Aerial':aerial,'Streets':streets},{'Buildings (ESCB; municipal fallback)':buildings,'Parcels (Saco GIS)':parcels}).addTo(map);",
  "const layerControl=L.control.layers({'Aerial':aerial,'Streets':streets},{'Buildings (ESCB; municipal fallback)':buildings,'Buildings (OpenStreetMap; incomplete)':osmBuildings,'Parcels (Saco GIS)':parcels}).addTo(map);",
  'layer control'
);
replaceOnce(
  "fetch('parcels.geojson').then(r=>{if(!r.ok)throw Error('parcels');return r.json()}).then(g=>parcels.addData(g)).catch(()=>{document.getElementById('notice').textContent+=' Parcels unavailable.'});",
  "fetch('parcels.geojson').then(r=>{if(!r.ok)throw Error('parcels');return r.json()}).then(g=>parcels.addData(g)).catch(()=>{document.getElementById('notice').textContent+=' Parcels unavailable.'});\n+fetch('buildings-osm.geojson').then(r=>{if(!r.ok)throw Error('osm buildings');return r.json()}).then(g=>osmBuildings.addData(g)).catch(()=>{});",
  'OSM data loading'
);
replaceOnce(
  'Blue: land below selected water elevation, regardless of water source. Buildings: Maine ESCB Contributor FeatureServer 25, styled with a filled outline for contrast; Saco parcels: public ArcGIS parcel layer. Saco AxisGIS/CAI Technologies was tested as a municipal candidate and is used only if its public image export contains visible building geometry. Not a flood forecast. Imagery © Esri and contributors.',
  'Blue: land below selected water elevation, regardless of water source. Buildings: Maine ESCB Contributor FeatureServer 25, styled with a filled outline for contrast; optional orange buildings: OpenStreetMap snapshot for this review extent, incomplete and not authoritative. Saco parcels: public ArcGIS parcel layer. Saco AxisGIS/CAI Technologies was tested as a municipal candidate and is used only if its public image export contains visible building geometry. OpenStreetMap data © OpenStreetMap contributors, ODbL. Not a flood forecast. Imagery © Esri and contributors.',
  'attribution'
);

html = html.replace(/\n\+/g, '\n');
fs.writeFileSync(path, html);
console.log(`Updated ${path} (${html.length} bytes)`);
