'use strict';

// Sprint 1: a compact, non-derived orientation layer. It only reuses values
// already rendered elsewhere; it never creates a beach condition or risk score.
const currentConditionValue=(value,unit='')=>value!==null&&value!==undefined&&value!==''&&Number.isFinite(Number(value))?Number(value).toFixed(unit.includes('ft')?2:1)+unit:'Unavailable';
function currentMarineSnapshot(at=now()){
 const station=state.marine?.['44007']||{};
 const observed=Date.parse(station.wave_observed_at||station.observed_at||'');
 const age=at-observed;
 const fresh=Number.isFinite(observed)&&age>=-10*60000&&age<=60*60000&&Number.isFinite(Number(state.marineSnapshotAt))&&at-Number(state.marineSnapshotAt)<=90*60000;
 if(!fresh)return {fresh:false,observed,station};
 return {fresh:true,observed,station};
}
function renderCurrentConditions(){
 const updated=$('currentConditionsUpdated');
 if(updated)updated.textContent=state.loading?'Updating Sources':state.lastAttempt?'Checked '+time(state.lastAttempt)+' ET':'Checking Sources';
 const latest=state.obs.at(-1),latestAt=Number(latest?.t),latestFresh=Number.isFinite(latestAt)&&now()-latestAt>=-10*60000&&now()-latestAt<45*60000;
 const water=$('currentObservedWater'),waterDetail=$('currentObservedWaterDetail');
 if(water)water.textContent=latest?currentConditionValue(latest.v,' ft MLLW'):'Unavailable';
 if(waterDetail)waterDetail.textContent=latest?(latestFresh?'Observed '+dayTime(latestAt)+' ET · Recent':'Observed '+dayTime(latestAt)+' ET · Stale'):'NOAA Portland gauge · Unavailable';
 const marine=currentMarineSnapshot(),station=marine.station;
 const wave=marine.fresh&&Number.isFinite(Number(station.wave_height_ft))?Number(station.wave_height_ft):null;
 const period=marine.fresh&&Number.isFinite(Number(station.dominant_period_sec))?Number(station.dominant_period_sec):null;
 const direction=marine.fresh&&Number.isFinite(Number(station.wave_direction_deg))?Number(station.wave_direction_deg):null;
 const sea=$('currentSeaState'),seaDetail=$('currentSeaStateDetail');
 if(sea)sea.textContent=wave===null?'Unavailable':wave.toFixed(1)+' ft waves';
 if(seaDetail)seaDetail.textContent=wave===null?'Buoy 44007 · Offshore observation unavailable':(period===null?'Buoy 44007 · Recent · Wave period unavailable':'Buoy 44007 · '+period.toFixed(0)+' s period'+(direction===null?'':' · '+windCompass(direction)+' direction')+' · '+(marine.fresh?'Recent':'Stale'));
 const weather=weatherObservationDisplay(state.weatherObservation,now(),60*60000),wind=$('currentWindWeather'),windDetail=$('currentWindWeatherDetail');
 if(wind)wind.textContent=Number.isFinite(weather.wind)?Math.round(weather.wind)+' mph wind'+(Number.isFinite(weather.temp)?' · '+Math.round(weather.temp)+'°F':''):'Unavailable';
 if(windDetail)windDetail.textContent=weather.fresh?'NWS '+state.weatherObservation.station+' · Observed '+dayTime(state.weatherObservation.t)+' ET · '+(Number.isFinite(weather.gust)?'gust '+Math.round(weather.gust)+' mph':'gust unavailable'):'Nearby NWS observation · Unavailable or Stale';
 const event=typeof normalizedEventState==='function'?normalizedEventState():{},alerts=event.official_alerts||state.alerts||[],hazard=$('currentHazardStatus'),hazardDetail=$('currentHazardDetail');
 const active=alerts.filter(item=>item&&(!item.ends||Date.parse(item.ends)>now()));
 if(hazard)hazard.textContent=active.length?active.length+' Active Alert'+(active.length===1?'':'s'):'No Active Alert';
 if(hazardDetail)hazardDetail.textContent=active.length?[...new Set(active.map(item=>item.event).filter(Boolean))].slice(0,2).join(' · ')+' · Official NWS':(state.errors.alerts?'NWS alert feed Unavailable':'Official NWS alert feed checked');
 const note=$('currentConditionsNote');if(note)note.textContent=state.errors.observed||state.errors.weatherObservation||state.marineFetchError?'Some observations are Unavailable or Stale. Missing data does not mean conditions are safe.':'Observed measurements, official forecasts, alerts, and derived guidance are shown separately.';
}
window.SacoCurrentConditions={currentMarineSnapshot,currentConditionValue,renderCurrentConditions};
