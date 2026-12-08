'use strict';
// SacoCast header conditions: observations, forecast guidance and official hazard labels stay distinct.
(function(){
 const precipRules=[['blizzard',/blizzard/i],['thunder',/thunder|lightning/i],['freezing',/freezing rain|ice pellets/i],['sleet',/sleet|wintry mix|rain and snow|snow and rain/i],['snow',/snow|flurries/i],['rain',/rain|showers|drizzle/i],['fog',/fog|mist/i],['cloud',/cloud|overcast/i],['sun',/sunny|clear|fair/i]];
 function classify(summary){return precipRules.find(([,re])=>re.test(summary||''))?.[0]||null;}
 function stormLabel(hazards){
  const names=(hazards||[]).map(a=>typeof a==='string'?a:(a?.properties?.event||a?.event||a?.label||'')).join(' ');
  return [['Blizzard',/blizzard/i],['Hurricane',/hurricane/i],['Tropical Storm',/tropical storm/i],["Nor’easter",/nor.easter/i],['Coastal Flood',/coastal flood/i],['Winter Storm',/winter storm/i],['High Surf',/high surf/i],['Storm Surge',/storm surge/i]].find(([,re])=>re.test(names))?.[0]||null;
 }
 function stormIcon(label){
  if(label==='Blizzard'||label==='Winter Storm')return 'blizzard';
  if(label==='Hurricane'||label==='Tropical Storm')return 'storm';
  if(label==='Nor’easter')return 'noreaster';
  if(label==='Coastal Flood')return 'coastal';
  if(label==='High Surf')return 'surf';
  if(label==='Storm Surge')return 'surge';
  return 'storm';
 }
 const shapes={
  sun:'<circle cx="32" cy="32" r="12" class="wx-sun"/><g class="wx-rays"><path d="M32 4v10M32 50v10M4 32h10M50 32h10M12 12l7 7M45 45l7 7M52 12l-7 7M19 45l-7 7"/></g>',
  cloud:'<path class="wx-cloud" d="M14 45h35a10 10 0 0 0 0-20 17 17 0 0 0-32-1A11 11 0 0 0 14 45Z"/>',
  rain:'<path class="wx-cloud" d="M13 34h37a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 13 34Z"/><g class="wx-drops"><path d="M14 38l-3 7"/><path d="M28 38l-3 7"/><path d="M42 38l-3 7"/><path class="wx-extra" d="M21 47l-3 7"/><path class="wx-extra" d="M49 46l-3 7"/><path class="wx-extra" d="M35 49l-3 7"/></g>',
  snow:'<path class="wx-cloud" d="M13 34h37a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 13 34Z"/><g class="wx-flakes"><path d="M16 41v8m-4-4h8"/><path d="M32 40v8m-4-4h8"/><path d="M48 42v8m-4-4h8"/><path class="wx-extra" d="M24 49v8m-4-4h8"/><path class="wx-extra" d="M41 50v8m-4-4h8"/></g>',
  sleet:'<path class="wx-cloud" d="M14 35h35a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 14 35Z"/><g class="wx-drops"><path d="M19 42l-4 9M34 42l-4 9"/></g><g class="wx-flakes"><path d="M49 42v13m-5-6h10"/></g>',
  freezing:'<path class="wx-cloud" d="M14 35h35a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 14 35Z"/><g class="wx-drops"><path d="M20 42l-4 9M43 42l-4 9"/></g><path class="wx-flakes" d="M28 55h13m-6-6v12"/>',
  thunder:'<path class="wx-cloud" d="M13 34h37a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 13 34Z"/><g class="wx-drops"><path d="M12 39l-4 10"/><path d="M49 39l-4 10"/></g><path class="wx-bolt" d="M33 32 23 46h10l-4 13 16-20H34Z"/>',
  fog:'<g class="wx-fog wx-fog-back"><path d="M8 23h45M15 34h39M7 45h45"/></g><g class="wx-fog wx-fog-front"><path d="M10 25h43M7 36h43M14 47h40"/></g>',
  wind:'<g class="wx-wind"><path d="M5 20h36q13 0 11-9t-12-2"/><path d="M4 32h47q9 0 8 7t-11 6"/><path d="M8 44h25q11 0 10 8"/><path class="wx-extra" d="M7 12h20"/><path class="wx-extra" d="M9 54h22"/></g><g class="wx-flow"><path d="M5 20h36q13 0 11-9t-12-2"/><path d="M4 32h47q9 0 8 7t-11 6"/><path d="M8 44h25q11 0 10 8"/><path class="wx-extra" d="M7 12h20"/><path class="wx-extra" d="M9 54h22"/></g>',
  storm:'<path class="wx-storm" d="M32 7a25 25 0 1 0 25 25M32 16a16 16 0 1 1-16 16M32 24a8 8 0 1 0 8 8"/><circle cx="32" cy="32" r="3" class="wx-eye"/>',
  blizzard:'<path class="wx-cloud" d="M13 34h37a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 13 34Z"/><g class="wx-flakes"><path d="M16 41v8m-4-4h8"/><path d="M32 40v8m-4-4h8"/><path d="M48 42v8m-4-4h8"/><path class="wx-extra" d="M24 49v8m-4-4h8"/><path class="wx-extra" d="M41 50v8m-4-4h8"/></g>',
  noreaster:'<path class="wx-cloud" d="M13 33h34a8 8 0 0 0 0-16 16 16 0 0 0-30-1A9 9 0 0 0 13 33Z"/><g class="wx-wind"><path d="M7 41h43M13 49h39M6 57h30"/></g>',
  coastal:'<g class="wx-water"><path d="M5 28q7-8 14 0t14 0 14 0 12 0M5 39q7-8 14 0t14 0 14 0 12 0M5 50q7-8 14 0t14 0 14 0 12 0"/></g>',
  surf:'<path class="wx-surf" d="M5 48q10-25 22-25 17-3 23 15-10-8-15 3-5 10-14 4-9-5-16 3Z"/><path class="wx-surf-foam" d="M22 25q16-7 25 9M5 54q8-4 16 0t16 0 16 0"/><path class="wx-surf-foam" d="M10 59h45"/>',
  surge:'<g class="wx-surge"><path d="M6 36q7-8 14 0t14 0 14 0 12 0M6 46q7-8 14 0t14 0 14 0 12 0M6 56q7-8 14 0t14 0 14 0 12 0"/></g><path class="wx-surge-arrow" d="M32 24V6m-7 7 7-7 7 7"/>'
 };
 function icon(type){return '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">'+(shapes[type]||shapes.cloud)+'</svg>';}
 function validSpeed(value){return typeof value==='number'&&Number.isFinite(value)&&value>=0&&value<=250?value:null;}
 function windMotion(wind,gust){
  const w=validSpeed(wind),g=validSpeed(gust),peak=Math.max(w??0,g??0);
  if(peak<8)return null;
  const level=peak>=39?'strong':peak>=25?'moderate':'light';
  const label=w!==null&&w>=39?'Strong Wind':g!==null&&g>=39?'Strong Gusts':w!==null&&w>=25?'Windy':g!==null&&g>=25?'Gusty':w!==null&&w>=8?'Breezy':'Wind Gusts';
  return {level,label,gusty:g!==null&&w!==null&&g-w>=8};
 }
 function precipitationMotion(summary,type){
  if(type==='blizzard')return 'strong';
  if(!['rain','snow','sleet','freezing'].includes(type))return 'normal';
  if(/\\b(heavy|intense)\\b/i.test(summary||''))return 'strong';
  if(/\\b(light|drizzle|flurries)\\b/i.test(summary||''))return 'light';
  return 'normal';
 }
 function surfMotion(marine,snapshotAt,at){
  const station=marine?.['44007'],stamp=Date.parse(station?.wave_observed_at||station?.observed_at||'');
  const age=at-stamp,snapshotAge=at-snapshotAt,height=station?.wave_height_ft;
  if(!Number.isFinite(snapshotAt)||snapshotAge< -600000||snapshotAge>5400000||!Number.isFinite(age)||age< -600000||age>3600000||typeof height!=='number'||!Number.isFinite(height)||height<0||height>100)return {level:'normal',height:null};
  return {level:height>=10?'strong':height>=5?'moderate':'light',height};
 }
 function observationDisplay(obs,at=Date.now()){
  const age=at-Number(obs?.t),fresh=Number.isFinite(age)&&age>=-10*60000&&age<=2*3600000;
  const temp=typeof obs?.temp==='number'&&Number.isFinite(obs.temp)&&obs.temp>=-100&&obs.temp<=140?obs.temp:null;
  const humidity=typeof obs?.humidity==='number'&&Number.isFinite(obs.humidity)&&obs.humidity>=0&&obs.humidity<=100?obs.humidity:null;
  return {fresh,temp:fresh?temp:null,humidity:fresh&&humidity!==null&&humidity>=80?humidity:null,station:fresh?String(obs?.station||'NWS station'):null,t:fresh?Number(obs.t):null};
 }
 function render(){
  const host=document.getElementById('headerWeather');if(!host||typeof state==='undefined')return;
  const t=Date.now(),obs=state.weatherObservation;
  const fresh=obs&&Number.isFinite(obs.t)&&t-obs.t>=0&&t-obs.t<=2*3600000;
  const forecast=(state.weatherForecast||[]).find(x=>x.t<=t&&x.end>t);
  const condition=classify(forecast?.summary);
  const wind=fresh?validSpeed(obs.wind):null,gust=fresh?validSpeed(obs.gust):null;
  const motion=windMotion(wind,gust);
  const hazards=[...(state.hazards?.alerts||[]),...(Array.isArray(state.alerts)?state.alerts:(state.alerts?.features||[]))];
  const officialStorm=stormLabel(hazards);
  const classifiedStorm=stormLabel((state.hazards?.active_modes||[]));
  const storm=officialStorm
   ?{label:officialStorm,source:'Official NWS alert'}
   :classifiedStorm?{label:classifiedStorm,source:'SacoCast hazard classification'}:null;
  const items=[];
  if(condition)items.push({type:condition,level:precipitationMotion(forecast?.summary,condition),label:condition==='sun'?'Clear / Sunny':condition==='cloud'?'Cloudy':condition==='freezing'?'Freezing Rain':condition==='sleet'?'Wintry Mix':condition==='thunder'?'Thunderstorms':condition[0].toUpperCase()+condition.slice(1),source:'NWS hourly forecast'});
  if(motion)items.push({type:'wind',level:motion.level,gusty:motion.gusty,label:motion.label,source:[wind!==null?'Observed '+Math.round(wind)+' mph':null,gust!==null?'Observed gust '+Math.round(gust)+' mph':null].filter(Boolean).join('; ')});
  if(storm){
   const type=storm.label==='Winter Storm'?'snow':stormIcon(storm.label),surf=type==='surf'?surfMotion(state.marine,state.marineSnapshotAt,t):null;
   items.push({type,level:surf?.level||(type==='blizzard'?'strong':'normal'),label:storm.label,source:storm.source+(surf?.height!=null?'; offshore buoy 44007 observed wave height '+surf.height.toFixed(1)+' ft (not shoreline runup)':'')});
  }
  if(!items.length)items.push({type:'cloud',label:'Weather Unavailable',source:'No current NWS forecast or wind observation'});
  host.replaceChildren();
  const iconRow=document.createElement('div');iconRow.className='header-weather-icons';
  for(const item of items.slice(0,3)){
   const el=document.createElement('div');el.className='header-weather-item';el.setAttribute('role','img');el.setAttribute('aria-label',item.label+' — '+item.source);
   el.setAttribute('data-weather',item.type);el.setAttribute('data-intensity',item.level||'normal');
   if(item.gusty)el.setAttribute('data-gusty','true');
   el.innerHTML=icon(item.type);
   const caption=document.createElement('span');caption.textContent=item.label;el.append(caption);iconRow.append(el);
  }
  host.append(iconRow);
  const current=observationDisplay(obs,t),forecastLabel=forecast?.summary?.trim();
  const parts=[];
  if(current.temp!==null)parts.push(Math.round(current.temp)+'°F');
  if(forecastLabel)parts.push(forecastLabel);
  if(current.humidity!==null)parts.push('Humidity '+Math.round(current.humidity)+'%');
  if(parts.length){
   const readout=document.createElement('div');readout.className='header-weather-readout';
   const text=document.createElement('strong');text.textContent=parts.join(' · ');readout.append(text);
   const source=document.createElement('small');
   source.textContent=[current.station,current.t?new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hour:'numeric',minute:'2-digit'}).format(current.t)+' ET measured':null,forecastLabel?'Condition from NWS hourly forecast':null].filter(Boolean).join(' · ')||'NWS hourly forecast condition';
   readout.append(source);host.append(readout);
  }
  host.hidden=items.length===0;
 }
 window.SacoHeaderWeather={classify,stormLabel,stormIcon,observationDisplay,windMotion,precipitationMotion,surfMotion,render};
 document.addEventListener('DOMContentLoaded',()=>{render();setInterval(render,60000);});
})();
