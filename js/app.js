'use strict';
function updateDeliveryStatus(){
 const node=$('deliveryStatus');if(!node||typeof getDataDeliveryStatus!=='function')return;
 const status=getDataDeliveryStatus(),published=status.manifestPublishedAt?fmt(Date.parse(status.manifestPublishedAt),{hour:'numeric',minute:'2-digit',timeZoneName:'short'}):null;
 const labels={
  independent:'Independent snapshot active',
  'pages-fallback':'Pages fallback active',
  'session-last-known-good':'Session last-known-good data',
  'browser-last-known-good':'Browser last-known-good data',
  'independent-unavailable':'Independent snapshot unavailable',
  unknown:'Checking delivery'
 };
 const prefix=labels[status.mode]||'Data delivery degraded';
 node.textContent=published&&status.mode==='independent'?prefix+' · published '+published:prefix+(status.error?' · source timestamps remain authoritative':'');
 node.className='sub delivery-status '+(status.mode==='independent'?'delivery-ok':'delivery-degraded');
}
function updateNotice(){const missing=[];if(state.errors.observed)missing.push('live gauge');if(state.errors.predicted)missing.push('astronomical tide');if(state.errors.model)missing.push('model forecast');if(state.errors.alerts)missing.push('NWS alerts');if(state.errors.weatherObservation)missing.push('nearby measured weather');if(state.errors.weatherForecast)missing.push('coastal-point weather forecast');const recent=state.obs.at(-1);const age=recent?now()-recent.t:Infinity;const stale=!!recent&&(age>=45*60000||age< -10*60000);const node=$('notice'),recovery=$('reloadPageBtn');if(!missing.length&&!stale){node.classList.add('hidden');if(recovery)recovery.hidden=true;return;}node.classList.remove('hidden');if(recovery)recovery.hidden=false;const lines=[];if(missing.length)lines.push('Some live feeds are unavailable: '+missing.join(', ')+'. A dash means no data, not zero risk.');if(stale)lines.push('The most recent gauge reading is '+relative(recent.t)+'; treat it as stale.');lines.push('Open the official NOAA/NWS links below for current conditions, or reload the page if this view does not recover.');$('noticeText').textContent=lines.join(' ');}
function arrangeDashboard(){
 const main=document.querySelector('main.shell'),status=document.querySelector('.panel.status'),metrics=document.querySelector('.metrics'),campEllis=$('campEllisPanel'),chart=document.querySelector('.main-grid'),brief=document.querySelector('.coastal-briefing'),intel=document.querySelector('.coastal-intelligence'),history=$('eventHistoryPanel'),weather=document.querySelector('.weather-panel'),alerts=document.querySelector('.alertpanel'),hub=document.querySelector('.camera-hub'),tools=$('coastalToolsDetails');
 if(!main)return;
 // Stable document order matches the visual and keyboard reading order.
 const intro=document.querySelector('.intro'),notice=$('notice'),focus=$('stormModePanel'),timeline=$('impactTimelinePanel'),winter=$('winterWeatherPanel'),tropical=$('tropicalPanel'),coastalIntelligence=$('coastalIntelligencePanel');
 // Current conditions are the first substantive dashboard content. Keep
 // official alerts prominent, but after users can orient themselves.
 for(const section of [intro,notice,focus,timeline,winter,tropical,status,metrics,weather,campEllis,coastalIntelligence,brief,chart,intel,alerts,hub,history,tools])if(section)main.append(section);
 const toolGrid=tools?.querySelector('.coastal-tools-grid');
 const groups=[['tideTools','Tides & Calendar',['.tablepanel','.calendar-panel']],['mapTools','Coastal Alert Map',['.coastal-map-panel']],['comparisonTools','January 2024 Gauge Reference',['.comparison-panel']],['sourceTools','Data Sources',['.sources']]];
 for(const [id,label,selectors] of groups){
  let group=$(id);if(!group&&toolGrid){group=document.createElement('details');group.id=id;group.className='tool-section';const summary=document.createElement('summary');summary.textContent=label;group.append(summary);toolGrid.append(group);}
  for(const selector of selectors){const section=document.querySelector(selector);if(section&&group)group.append(section);}
 }
 const threshold=document.querySelector('.threshold-reference');if(threshold&&chart)chart.append(threshold);
 const hourly=$('hourlyWeatherPanel');if(hourly&&weather){let detail=$('hourlyDetails');if(!detail){detail=document.createElement('details');detail.id='hourlyDetails';const sum=document.createElement('summary');sum.textContent='Hourly Forecast';detail.append(sum);weather.append(detail);}detail.append(hourly);}
 document.querySelectorAll('.table-wrap').forEach(table=>{table.tabIndex=0;table.setAttribute('role','region');table.setAttribute('aria-label','Scrollable data table');});
 document.querySelectorAll('.section-links a').forEach(link=>link.addEventListener('click',()=>{const target=$(link.hash.slice(1));if(target){let parent=target;while(parent){if(parent.tagName==='DETAILS')parent.open=true;parent=parent.parentElement;}target.scrollIntoView({block:'start'});}}));
 const cameraPanels=hub?.querySelector('.camera-panels');
 let savedCamera='ferry-camera';try{const value=localStorage.getItem('sacocast-selected-camera')||sessionStorage.getItem('sacocast-selected-camera');if(value==='abellona-camera')savedCamera=value;}catch(_err){}
 for(const cls of ['ferry-camera','abellona-camera']){const camera=document.querySelector('main > .'+cls);if(camera&&cameraPanels)cameraPanels.append(camera);}
 cameraPanels?.querySelectorAll('.ferry-camera').forEach(camera=>{camera.hidden=savedCamera==='abellona-camera'?!camera.classList.contains('abellona-camera'):camera.classList.contains('abellona-camera');});
 const choices=hub?.querySelectorAll('[data-camera]');
 choices?.forEach(button=>{const selected=button.dataset.camera===savedCamera;button.classList.toggle('active',selected);button.setAttribute('aria-pressed',String(selected));});
 choices?.forEach(button=>button.addEventListener('click',()=>{
  const selectedCamera=button.dataset.camera;
  try{localStorage.setItem('sacocast-selected-camera',selectedCamera);sessionStorage.setItem('sacocast-selected-camera',selectedCamera);}catch(_err){}
  cameraPanels?.querySelectorAll('.ferry-camera').forEach(camera=>{
   const selected=selectedCamera==='abellona-camera'
    ?camera.classList.contains('abellona-camera')
    :!camera.classList.contains('abellona-camera');
   if(selected)return;
   camera.querySelector('video')?.pause();
   if(camera.classList.contains('ferry-camera')&&window.SacoFerryCamera)window.SacoFerryCamera.deactivate();
  });
  choices.forEach(choice=>{const selected=choice===button;choice.classList.toggle('active',selected);choice.setAttribute('aria-pressed',String(selected));});
  cameraPanels?.querySelectorAll('.ferry-camera').forEach(camera=>{
   camera.hidden=button.dataset.camera==='abellona-camera'
    ?!camera.classList.contains('abellona-camera')
    :camera.classList.contains('abellona-camera');
  });
  document.dispatchEvent(new CustomEvent('sacocast:camera-selected',{detail:{camera:selectedCamera}}));
 }));
 // Reassert this after all section moves so official products stay above
 // derived summaries and supporting content in every rendered layout.

}
function updateClock(){
 $('currentClock').textContent=fmt(now(),{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'});
 const o=state.obs.at(-1),age=o?now()-o.t:Infinity,healthy=!!o&&age>=-10*60000&&age<45*60000;
 const gaugeBadge=$('healthObserved');if(gaugeBadge){gaugeBadge.textContent=healthy?'Measured '+time(o.t)+' ET':o?'Delayed':'Unavailable';gaugeBadge.className='badge '+(healthy?'ok':'fail');}
 $('liveDot').className='dot '+(healthy?'good':state.loading?'warn':'bad');
 $('liveText').textContent=healthy?'Portland Gauge · '+relative(o.t):state.loading?'Checking Portland Gauge':o?'Portland Gauge Delayed':'Portland Gauge Unavailable';
 const missing=Object.keys(state.errors),extra=[];
 if(state.marineFetchError||Object.values(state.marine||{}).some(x=>x?.stale))extra.push('marine observations');
 if(state.hazardsError)extra.push('coastal guidance');if(state.briefingError)extra.push('briefing');
 const issues=[...missing,...extra];
 const checked=state.lastAttempt?'Checked '+time(state.lastAttempt)+' ET':'Checking Sources';
 $('syncTime').textContent=checked+(state.loading?' · Updating Sources':issues.length?' · Some Sources Unavailable or Delayed':' · See Individual Source Times');
 const availability=$('sourceAvailability');if(availability){availability.hidden=!extra.length||missing.length>0;availability.textContent='Some sources are unavailable or delayed. Check Data Sources for individual status.';}
}

function render(){renderSummary();renderHistoricalComparison();renderMarine();renderWeather();renderTable();renderCalendar();renderCoastalIntelligence();renderWaveIntelligence();renderAlerts();renderChart();renderBriefing();renderHazards();renderCampEllisForecast();if(window.SacoLocationProfiles)window.SacoLocationProfiles.renderLocationSelector();if(typeof renderMarineForecast==='function')renderMarineForecast();if(window.SacoCurrentConditions)window.SacoCurrentConditions.renderCurrentConditions();updateNotice();updateDeliveryStatus();updateClock();}
async function load(){
if(state.loading)return;state.loading=true;try{const {delivery}=await getPublicationModule();await delivery.refresh();}catch(_){/* Existing publication remains available and reports its age. */}state.lastAttempt=now();updateClock();const t=now(),start=ymd(t-3*86400000),end=ymd(t+4*86400000);
await loadLocationProfiles();
const calls=[
['observed',query('water_level',{date:'recent'}),data=>{const pts=decodeObservations(data);if(!pts.length)throw Error('No valid Portland gauge observations returned');state.obs=pts;},0],
['predicted',query('predictions',{begin_date:start,end_date:end,interval:'6'}),data=>{const pts=decodeSeries(data,['predictions','data']);if(!pts.length)throw Error('No short-range tide predictions returned');state.predShort=pts;combinePredictions();},5*60000],
['longTide',query('predictions',{begin_date:ymd(t),end_date:ymd(t+30*86400000),interval:'15'}),data=>{const pts=decodeSeries(data,['predictions','data']);if(!pts.length)throw Error('No 30-day tide predictions returned');state.predLong=pts;combinePredictions();},6*3600000],
['highs',query('predictions',{begin_date:ymd(t),end_date:ymd(t+30*86400000),interval:'hilo'}),data=>{const pts=decodeHighs(data);if(!pts.length)throw Error('No 30-day high tide predictions returned');state.highs=pts;},6*3600000],
['model',query('ofs_water_level',{begin_date:ymd(t-86400000),end_date:ymd(t+4*86400000)}),data=>{const pts=decodeSeries(data,['data','predictions','ofs_water_level','forecast']);const future=pts.filter(p=>p.t>t-10*60000&&p.t<t+72*3600000);if(!future.length)throw Error('No near-term model guidance returned');state.model=pts.filter(p=>p.t<=t+72*3600000);},0],
['alerts','https://api.weather.gov/alerts/active?point=43.48,-70.38',data=>{const checked=assessNwsAlertFeed(data,{nowMs:now(),fetchedAtMs:now()});if(checked.status==='unavailable')throw Error(checked.reason||'No valid NWS alert response');state.alerts=data.features;state.alertsActiveCount=checked.alerts.length;},0]
];
for(const [name,url,save,interval] of calls){if(interval&&!shouldFetch(name,interval))continue;try{const data=await getJSON(url);save(data);state.lastFetched[name]=now();delete state.errors[name];if(['observed','predicted','model','alerts'].includes(name))health('health'+name[0].toUpperCase()+name.slice(1),true,name==='alerts'?state.alertsActiveCount+' active':'Connected');state.lastSuccess=now();}catch(err){if(name==='model')state.model=[];state.errors[name]=String(err?.message||err);if(['observed','predicted','model','alerts'].includes(name))health('health'+name[0].toUpperCase()+name.slice(1),false,'Unavailable');console.warn('Saco Coast Watch '+name+':',err);}render();if(name!=='alerts')await new Promise(r=>setTimeout(r,250));}
 await Promise.all([loadWeather(),loadMarine(),loadMarineForecast(),loadBriefing(),loadHazards(),loadCampEllisForecast(),loadCoastalIntelligence()]);state.loading=false;$('lastUpdated').textContent='Last checked '+fmt(now(),{hour:'numeric',minute:'2-digit',timeZoneName:'short'})+' · 60-second live checks';updateDeliveryStatus();render();
}
function exportCSV(){const timestamps=new Set([...state.obs,...state.pred,...state.model].map(x=>x.t));const lines=['utc_time,observed_ft_MLLW,astronomical_tide_ft_MLLW,model_guidance_ft_MLLW'];const obs=new Map(state.obs.map(x=>[x.t,x.v])),pred=new Map(state.pred.map(x=>[x.t,x.v])),model=new Map(state.model.map(x=>[x.t,x.v]));for(const t of [...timestamps].sort((a,b)=>a-b)){lines.push([new Date(t).toISOString(),obs.get(t)??'',pred.get(t)??'',model.get(t)??''].join(','));}const blob=new Blob([lines.join('\n')+'\n'],{type:'text/csv;charset=utf-8'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='SacoCast-'+ymd(now())+'.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
$('exportBtn').addEventListener('click',exportCSV);
$('briefOpen').addEventListener('click',()=>{const d=$('briefingDialog');if(typeof d.showModal==='function')d.showModal();else d.setAttribute('open','');});
$('briefClose').addEventListener('click',()=>$('briefingDialog').close());
$('briefingDialog').addEventListener('click',e=>{if(e.target===$('briefingDialog'))$('briefingDialog').close();});
async function refreshInPlace(){const button=$('refreshBtn');if(state.loading)return;button.disabled=true;button.textContent='Refreshing…';button.setAttribute('aria-busy','true');const status=$('syncTime');if(status)status.textContent='Refreshing verified data';try{await load();}finally{button.disabled=false;button.textContent='↻ Refresh';button.removeAttribute('aria-busy');updateClock();}}
$('refreshBtn').addEventListener('click',refreshInPlace);
document.addEventListener('change',event=>{if(event.target?.id==='locationSelect'&&window.SacoLocationProfiles)window.SacoLocationProfiles.selectLocation(event.target.value);});
$('reloadPageBtn').addEventListener('click',()=>window.location.reload());
document.querySelectorAll('[data-days]').forEach(btn=>btn.addEventListener('click',()=>{state.days=Number(btn.dataset.days);document.querySelectorAll('[data-days]').forEach(b=>{b.classList.toggle('active',b===btn);b.setAttribute('aria-pressed',String(b===btn));});render();}));
$('showFlood').addEventListener('change',e=>{state.showFlood=e.target.checked;renderChart();});$('showModel').addEventListener('change',e=>{state.showModel=e.target.checked;renderChart();});
arrangeDashboard();
setInterval(updateClock,10000);setInterval(()=>{if(!document.hidden)load();},60*1000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&(!state.lastAttempt||now()-state.lastAttempt>=60*1000))load();});document.addEventListener('sacocast:section-toggle',()=>{renderChart();renderCalendar();});let chartResizeTimer;window.addEventListener('resize',()=>{clearTimeout(chartResizeTimer);chartResizeTimer=setTimeout(renderChart,120);});load();
