'use strict';
const LOCATION_REGISTRY_URL='data/locations/v1.json';
function validateLocationRegistry(registry){
 if(!registry||registry.schema_version!==1||registry.registry_version!=='locations-v1'||!Array.isArray(registry.locations)||!registry.locations.length)throw Error('Location registry is missing or unsupported');
 const ids=new Set();
 for(const location of registry.locations){
  if(!location||typeof location.id!=='string'||!location.id||ids.has(location.id))throw Error('Location registry contains an invalid or duplicate id');
  ids.add(location.id);
  if(typeof location.display_name!=='string'||!location.reference||!location.observations||!location.forecast)throw Error('Location profile is incomplete: '+location.id);
  const reference=location.reference;
  const hasCoordinates=Number.isFinite(reference.latitude)&&Number.isFinite(reference.longitude);
  if(hasCoordinates&&(!Number.isFinite(reference.latitude)||reference.latitude<-90||reference.latitude>90||reference.longitude<-180||reference.longitude>180))throw Error('Location coordinates are invalid: '+location.id);
  if(!hasCoordinates&&(reference.latitude!==null||reference.longitude!==null))throw Error('Unverified location coordinates must be null: '+location.id);
  const point=location.forecast.point||{};
  if(point.grid!==null&&point.grid!==undefined&&(!Number.isInteger(point.grid.x)||!Number.isInteger(point.grid.y)||typeof point.grid.office!=='string'))throw Error('Forecast grid is malformed: '+location.id);
  const zone=location.forecast.marine_zone||{};
  if(zone.id!==null&&zone.id!=='ANZ154')throw Error('Unsupported marine zone: '+location.id);
 }
 if(typeof registry.default_location_id!=='string'||!ids.has(registry.default_location_id))throw Error('Default location is not in the registry');
 return registry;
}
function locationProfile(id){return (state.locationRegistry?.locations||[]).find(location=>location.id===id)||null;}
function selectedLocationProfile(){return locationProfile(state.selectedLocationId)||locationProfile(state.locationRegistry?.default_location_id);}
function saveSelectedLocation(id){try{localStorage.setItem('sacocast-selected-location',id);}catch(_err){/* preference persistence is best effort */}}
function readSelectedLocation(registry){try{const stored=localStorage.getItem('sacocast-selected-location');if(stored&&registry.locations.some(location=>location.id===stored))return stored;}catch(_err){}return registry.default_location_id;}
function locationCameraText(profile){const cameras=profile?.cameras||[];return cameras.length?'Available camera: '+cameras.map(camera=>camera.name).join(', '):'No verified public camera is registered for this profile.';}
function renderLocationSelector(){
 const select=$('locationSelect'),note=$('locationApplicability'),profile=selectedLocationProfile();if(!select||!profile)return;
 select.replaceChildren();
 for(const location of state.locationRegistry.locations){const option=document.createElement('option');option.value=location.id;option.textContent=location.display_name;option.selected=location.id===profile.id;select.append(option);}
 select.setAttribute('aria-label','Choose public coastal location');
 if(note){const zone=profile.forecast?.marine_zone?.id;const point=profile.forecast?.point?.grid;note.textContent='Selected profile changes public metadata, camera links and applicable official guidance. Portland water levels remain regional; buoy 44007 remains offshore. '+(zone?'Marine region: '+zone+' · '+(profile.forecast.marine_zone.description||'regional coastal waters')+'. ':'Marine region: unavailable for this profile. ')+(point?'Point forecast grid: '+point.office+'/'+point.x+','+point.y+'. ':'Point forecast grid: not independently verified for this profile. ')+locationCameraText(profile);}
 const link=$('weatherForecastLink');if(link){const url=profile.forecast?.point?.url;link.href=url||'https://www.weather.gov/gyx/';link.textContent=url?'Official coastal-point forecast ↗':'Official NWS Gray forecast region ↗';}
 const cameraNote=$('locationCameraNote');if(cameraNote)cameraNote.textContent=locationCameraText(profile);
}
function selectLocation(id){const profile=locationProfile(id);if(!profile)return;state.selectedLocationId=id;saveSelectedLocation(id);renderLocationSelector();if(typeof loadMarineForecast==='function')loadMarineForecast();}
async function loadLocationProfiles(){
 try{const response=await fetch(LOCATION_REGISTRY_URL,{cache:'no-store',headers:{Accept:'application/json'}});if(!response.ok)throw Error('HTTP '+response.status);const registry=validateLocationRegistry(await response.json());state.locationRegistry=registry;state.selectedLocationId=readSelectedLocation(registry);delete state.locationError;renderLocationSelector();}
 catch(error){state.locationError=String(error?.message||error);state.locationRegistry=null;state.selectedLocationId=null;const note=$('locationApplicability');if(note)note.textContent='Location profiles are unavailable. Existing Saco Bay regional observations remain available; no location-specific interpretation was added.';}
}
window.SacoLocationProfiles={validateLocationRegistry,locationProfile,selectedLocationProfile,selectLocation,renderLocationSelector,loadLocationProfiles,readSelectedLocation,saveSelectedLocation};
