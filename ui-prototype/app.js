'use strict';

const $ = id => document.getElementById(id);
const now = () => Date.now();
const fmtTime = value => { const t = Date.parse(value || ''); return Number.isFinite(t) ? new Intl.DateTimeFormat('en-US',{hour:'numeric',minute:'2-digit',timeZone:'America/New_York'}).format(t) : 'time unavailable'; };
const fmtAge = value => { const t = Date.parse(value || ''); if (!Number.isFinite(t)) return 'time unavailable'; const mins = Math.max(0, Math.round((now()-t)/60000)); return mins < 2 ? 'just now' : `${mins} min ago`; };
const finite = value => Number.isFinite(Number(value)) ? Number(value) : null;

function precipType(summary='') {
  const rules=[['blizzard',/blizzard/i],['thunder',/thunder|lightning/i],['freezing',/freezing rain|ice pellets/i],['sleet',/sleet|wintry mix|rain and snow|snow and rain/i],['snow',/snow|flurries/i],['rain',/rain|showers|drizzle/i],['fog',/fog|mist/i],['cloud',/cloud|overcast/i],['sun',/sunny|clear|fair/i]];
  return rules.find(([,re])=>re.test(summary))?.[0] || 'cloud';
}
const labels={sun:'Clear',cloud:'Cloudy',rain:'Rain',snow:'Snow',sleet:'Wintry mix',freezing:'Freezing rain',thunder:'Thunderstorms',fog:'Fog',blizzard:'Blizzard'};
function weatherSvg(type){
  const cloud='<path class="wx-cloud" d="M14 37h35a9 9 0 0 0 0-18 17 17 0 0 0-32-1A10 10 0 0 0 14 37Z"/>';
  const shapes={sun:'<circle cx="32" cy="28" r="12" class="wx-sun"/><g class="wx-rays"><path d="M32 4v10M32 46v10M8 28h10M46 28h10M15 11l7 7M42 39l7 7M49 11l-7 7M22 39l-7 7"/></g>',cloud, rain:cloud+'<g class="wx-drops"><path d="M20 43l-4 9M34 43l-4 9M48 43l-4 9"/></g>', snow:cloud+'<g class="wx-flakes"><path d="M20 42v13m-5-6h10M43 42v13m-5-6h10"/></g>', sleet:cloud+'<g class="wx-drops"><path d="M19 42l-4 9M34 42l-4 9"/></g><g class="wx-flakes"><path d="M49 42v13m-5-6h10"/></g>', freezing:cloud+'<g class="wx-drops"><path d="M20 42l-4 9M43 42l-4 9"/></g><path class="wx-flakes" d="M28 55h13m-6-6v12"/>', thunder:cloud+'<path class="wx-bolt" d="M34 36 24 50h10l-4 12 16-20H35Z"/>', fog:'<g class="wx-fog"><path d="M8 23h45M15 34h39M7 45h45"/></g>', blizzard:cloud+'<g class="wx-flakes"><path d="M17 42v13m-5-6h10M33 42v13m-5-6h10M49 42v13m-5-6h10"/></g>'};
  return `<svg viewBox="0 0 64 64" focusable="false" aria-hidden="true">${shapes[type]||cloud}</svg>`;
}

function setMotion(on){ document.body.classList.toggle('motion-off',!on); $('motionToggle').setAttribute('aria-pressed',String(on)); $('motionToggle').textContent=`Motion: ${on?'on':'off'}`; localStorage.setItem('sacocast-motion',on?'on':'off'); }
function windDirection(value){ return value || 'Direction unavailable'; }
function sourceStatus(generated){ const t=Date.parse(generated||''); return Number.isFinite(t) ? `Feeds generated ${fmtAge(generated)}` : 'Feed timestamp unavailable'; }
function activeAlerts(doc){ return Array.isArray(doc?.features) ? doc.features : []; }

function renderChart(rows, wave){
  const host=$('marineChart'); host.replaceChildren();
  const valid=(rows||[]).filter(r=>finite(r.wind_mph)!==null).slice(0,12);
  if(!valid.length){ $('chartStatus').textContent='NWS hourly wind forecast unavailable; chart withheld.'; $('windRange').textContent='Unavailable'; $('windRange').setAttribute('aria-label','Wind forecast unavailable'); return; }
  const width=720,height=220,pad=28,max=Math.max(20,...valid.map(r=>finite(r.wind_mph))),barW=Math.max(10,(width-pad*2)/valid.length-6);
  const bars=valid.map((r,i)=>{const v=finite(r.wind_mph),h=Math.max(4,(v/max)*(height-pad*2));const x=pad+i*((width-pad*2)/valid.length)+3,y=height-pad-h;return `<rect class="wind-bar" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" rx="5"><title>${fmtTime(r.start)} · ${Math.round(v)} mph · ${r.summary||'NWS forecast'}</title></rect>`;}).join('');
  const labels=valid.map((r,i)=>{const x=pad+i*((width-pad*2)/valid.length)+barW/2+3;return i%2===0?`<text x="${x.toFixed(1)}" y="${height-7}" text-anchor="middle">${fmtTime(r.start)}</text>`:'';}).join('');
  const waveMarker=wave!==null?`<line class="wave-marker" x1="${pad}" y1="${height-pad-8}" x2="${width-pad}" y2="${height-pad-8}"/><text class="wave-label" x="${width-pad}" y="${height-pad-14}" text-anchor="end">NDBC observed wave ${wave.toFixed(1)} ft</text>`:'';
  host.innerHTML=`<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true"><path class="chart-grid" d="M${pad} ${height-pad-1}H${width-pad}M${pad} ${(height/2).toFixed(1)}H${width-pad}M${pad} ${pad}H${width-pad}"/>${bars}${waveMarker}${labels}</svg>`;
  host.setAttribute('aria-label',`NWS hourly wind forecast for the next ${valid.length} periods${wave!==null?`; latest NDBC observed wave height ${wave.toFixed(1)} feet`:''}.`);
  const vals=valid.map(r=>finite(r.wind_mph)); $('windRange').textContent=`${Math.round(Math.min(...vals))}–${Math.round(Math.max(...vals))} mph`; $('chartStatus').textContent=`NWS hourly wind guidance · ${valid.length} forecast periods · checked ${fmtAge(window.__generatedAt)}`;
}

function render(data){
  const {wind,hazards,alerts}=data; const rows=(hazards?.hourly_full||hazards?.hourly||[]).filter(r=>Date.parse(r.start||'')>=now()-3600000).slice(0,12); const current=rows[0]||{}; const station=wind?.stations?.['44007']||null; const wave=finite(station?.wave_height_ft); const windNow=finite(current.wind_mph); const condition=precipType(current.summary||'');
  window.__generatedAt=hazards?.generated_at||wind?.generated_at;
  $('temperature').textContent=finite(current.temperature_f)!==null?`${Math.round(current.temperature_f)}°F`:'--'; $('condition').textContent=current.summary||'Condition unavailable'; $('weatherSource').textContent=`NWS hourly forecast · ${fmtTime(current.start)}`; $('weatherIcon').innerHTML=weatherSvg(condition); $('weatherIcon').setAttribute('aria-label',labels[condition]||'Weather');
  $('windValue').innerHTML=windNow!==null?`${Math.round(windNow)} <small>mph</small>`:'-- <small>mph</small>'; $('windTrend').textContent=windNow!==null?`${windDirection(current.wind_direction)} · gust ${finite(current.gust_mph)!==null?Math.round(current.gust_mph):'—'} mph`:'Unavailable'; $('windDetail').textContent=windNow!==null?`NWS forecast · ${fmtTime(current.start)}`:'NWS wind forecast unavailable';
  $('waveValue').innerHTML=wave!==null?`${wave.toFixed(1)} <small>ft</small>`:'-- <small>ft</small>'; $('waveTrend').textContent=wave!==null?`Observed ${fmtAge(station.wave_observed_at||station.observed_at)}`:'Unavailable'; $('waveDetail').textContent=wave!==null?'NDBC 44007 significant wave height · offshore observation':'NDBC 44007 wave observation unavailable';
  const nextWet=rows.find(r=>r.precip_type&&r.precip_type!=='Dry / Clouds'&&finite(r.precip_probability_pct)!==null&&r.precip_probability_pct>0); $('precipValue').textContent=nextWet?`${Math.round(nextWet.precip_probability_pct)}%`:'0%'; $('precipTrend').textContent=nextWet?(nextWet.precip_type||'Precipitation'):'No precipitation signal'; $('precipDetail').textContent=nextWet?`${nextWet.summary||'NWS forecast'} · ${fmtTime(nextWet.start)}`:'NWS hourly forecast guidance';
  const items=activeAlerts(alerts); $('alertHeading').textContent=items.length?`${items.length} official coastal alert${items.length===1?'':'s'} active`:'No official coastal alerts'; $('alertSummary').textContent=items.length?'Review the latest NWS alert details before making a coastal decision.':'The generated NWS alert feed returned no active features. Missing feeds are never treated as safe.'; $('notice').className=`notice ${items.length?'notice-alert':'notice-clear'}`; $('noticeIcon').textContent=items.length?'!':'✓';
  $('coverageChip').innerHTML=`<i></i> ${rows.length?'Forecast connected':'Forecast unavailable'}`; $('sourceState').innerHTML=`<i></i> ${sourceStatus(window.__generatedAt)}`; $('sourceDetail').textContent=`NWS hourly: ${rows.length?'available':'unavailable'} · NDBC 44007 wave: ${wave!==null?'available':'unavailable'} · NWS alerts: ${items.length?'active':'no active alerts'}`; $('updated').textContent=window.__generatedAt?`Generated ${fmtAge(window.__generatedAt)}`:'Not updated'; $('waveRange').textContent=wave!==null?`${wave.toFixed(1)} ft observed`:'Unavailable'; renderChart(rows,wave);
  const list=$('briefList'); list.replaceChildren(); const briefs=[['01',rows.length?'Wind guidance is available for the next forecast periods.':'Wind guidance is unavailable.','Use the official NWS forecast link when the generated feed is unavailable.'],['02',wave!==null?'Offshore wave observation is available.':'Offshore wave observation is unavailable.','NDBC 44007 is offshore context, not a local breaking-wave measurement.'],['03',items.length?'Official coastal alerts require review.':'No official coastal alerts are currently in the generated feed.','Missing or stale source data is not an all-clear.']]; for(const [n,title,text] of briefs){const li=document.createElement('li');li.innerHTML=`<span class="brief-num">${n}</span><div><b>${title}</b><p>${text}</p></div>`;list.append(li);}
}

async function load(){
  $('sourceState').innerHTML='<i></i> Loading generated NOAA feeds';
  try{const [windR,hazardsR,alertsR]=await Promise.all([fetch('../data/wind.json',{cache:'no-store'}),fetch('../data/hazards.json',{cache:'no-store'}),fetch('../data/coastal-alerts.json',{cache:'no-store'})]); if(!windR.ok||!hazardsR.ok||!alertsR.ok)throw Error('one or more generated feeds unavailable'); const [wind,hazards,alerts]=await Promise.all([windR.json(),hazardsR.json(),alertsR.json()]); render({wind,hazards,alerts});}
  catch(error){$('sourceState').innerHTML='<i></i> Generated feeds unavailable'; $('sourceDetail').textContent='Generated feeds unavailable; no values are being presented as current or safe.'; $('chartStatus').textContent='Forecast unavailable; chart withheld.'; $('alertHeading').textContent='Coastal alert feed unavailable'; $('alertSummary').textContent='The feed could not be read. Missing data is not an all-clear.'; $('notice').className='notice notice-alert'; $('noticeIcon').textContent='!';}
}

const saved=localStorage.getItem('sacocast-motion'); setMotion(saved?saved==='on':!matchMedia('(prefers-reduced-motion: reduce)').matches); $('motionToggle').addEventListener('click',()=>setMotion(document.body.classList.contains('motion-off'))); $('details').addEventListener('click',()=>document.querySelector('.notice').animate?.([{filter:'brightness(1)'},{filter:'brightness(1.3)'},{filter:'brightness(1)'}],{duration:650})); $('refresh').addEventListener('click',()=>{ $('refresh').disabled=true; load().finally(()=>setTimeout(()=>$('refresh').disabled=false,500)); }); load();
