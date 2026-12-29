'use strict';

function normalizedEventState(){
 const snapshot=state.briefing?.current_snapshot||{};
 const fromBrief=snapshot.event_state||snapshot.hazards?.event_state;
 if(fromBrief)return fromBrief;
 if(state.hazards?.event_state)return state.hazards.event_state;
 const modes=[...(state.hazards?.active_modes||[])];
 return {phase:modes.length?'Approaching':'Routine',show_focus:modes.length>0,primary_display:modes[0]?.label||'Routine Coastal Conditions',impact:state.hazards?.severity||{level:'green',label:'Routine',rank:0},recent_impact:{level:'green',label:'Routine',rank:0},event_identity:null,active_hazards:modes,official_alerts:state.hazards?.alerts||[],recent_impacts:[],reasons:[]};
}
function sourceHazards(){return state.briefing?.current_snapshot?.hazards||state.hazards||{};}
function hazardModeList(){return normalizedEventState().active_hazards||[];}
function hazardSeverity(){return normalizedEventState().impact||{level:'green',label:'Routine',rank:0};}
function eventDisplayTitle(eventState=normalizedEventState()){return eventState?.event_identity?.label||eventState?.primary_display||'Adaptive Event';}
function formatDataCoverage(coverage={}){const missing=coverage.missing||[],unassessed=coverage.unassessed||[];if(!Number.isFinite(coverage.available)||!Number.isFinite(coverage.total))return 'Data coverage unavailable';const assessed=Number.isFinite(coverage.assessed)?coverage.assessed:coverage.total;let text=`Data available: ${coverage.available} of ${coverage.total} source types`;if(assessed<coverage.total)text+=` · ${coverage.total-assessed} not checked in this feed`;if(missing.length)text+=` · No current data: ${missing.slice(0,2).join(', ')}`;if(unassessed.length&&assessed===coverage.total)text+=` · Not checked: ${unassessed.slice(0,2).join(', ')}`;return text;}
function eventMetric(label,value,detail){const node=document.createElement('div');node.className='event-metric';const caption=document.createElement('span');caption.textContent=label;const strong=document.createElement('strong');strong.textContent=value||'--';node.append(caption,strong);if(detail){const small=document.createElement('small');small.textContent=detail;node.append(small);}return node;}
function fmtHaz(value,digits=1,suffix=''){if(value===null||value===undefined||value==='')return '--';const n=typeof value==='number'?value:typeof value==='string'?Number(value):NaN;return Number.isFinite(n)?n.toFixed(digits)+suffix:'--';}
function officialAlertKind(event){const text=String(event||'');if(/warning/i.test(text))return 'Warning';if(/watch/i.test(text))return 'Watch';if(/advisory/i.test(text))return 'Advisory';if(/statement/i.test(text))return 'Statement';return 'Official product';}
function officialAlertRank(alert){return ({Warning:4,Watch:3,Advisory:2,Statement:1})[officialAlertKind(alert?.event)]||0;}
function firstValidAlertTime(...values){for(const value of values){const parsed=Date.parse(value||'');if(Number.isFinite(parsed))return parsed;}return null;}
function officialAlertText(value){return String(value||'').replace(/\s+/g,' ').trim().toLowerCase();}
function officialAlertStableValue(value){if(Array.isArray(value))return value.map(officialAlertStableValue).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));if(value&&typeof value==='object'){return Object.keys(value).sort().reduce((out,key)=>{out[key]=officialAlertStableValue(value[key]);return out;},{});}return value;}
function officialAlertCoverage(alert){return{area:officialAlertText(alert.area),geocode:JSON.stringify(officialAlertStableValue(alert.geocode||'')),geometry:JSON.stringify(officialAlertStableValue(alert.geometry||''))};}
function officialAlertCoverageConflicts(left,right){const a=officialAlertCoverage(left),b=officialAlertCoverage(right);return Boolean(a.area&&b.area&&a.area!==b.area||a.geocode!=='""'&&b.geocode!=='""'&&a.geocode!==b.geocode||a.geometry!=='""'&&b.geometry!=='""'&&a.geometry!==b.geometry);}
function officialAlertCoverageMatches(left,right){const a=officialAlertCoverage(left),b=officialAlertCoverage(right);return !officialAlertCoverageConflicts(left,right)&&Boolean(a.area&&b.area&&a.area===b.area||a.geocode!=='""'&&b.geocode!=='""'&&a.geocode===b.geocode||a.geometry!=='""'&&b.geometry!=='""'&&a.geometry===b.geometry);}
function officialAlertContent(alert){return [alert.headline,alert.description,alert.instruction].map(officialAlertText);}
function officialAlertIdentityConflicts(left,right){for(const field of ['severity','urgency','certainty','category','response','status','messageType','parameters']){const a=left[field],b=right[field];if(a===null||a===undefined||a===''||b===null||b===undefined||b==='')continue;if(JSON.stringify(officialAlertStableValue(a))!==JSON.stringify(officialAlertStableValue(b)))return true;}return false;}
function sameOfficialAlert(left,right){if(officialAlertText(left.event)!==officialAlertText(right.event)||left.validFrom!==right.validFrom||left.validThrough!==right.validThrough)return false;const leftId=officialAlertText(left.productId||left.identifier),rightId=officialAlertText(right.productId||right.identifier);if(leftId&&rightId)return leftId===rightId&&!officialAlertCoverageConflicts(left,right);if(!officialAlertCoverageMatches(left,right)||officialAlertIdentityConflicts(left,right))return false;const a=officialAlertContent(left),b=officialAlertContent(right);return a.join('\u0001')===b.join('\u0001')&&a.some(Boolean);}
function mergeOfficialAlert(left,right){const merged={...left},sources=[...(left.sources||[left.source]),...(right.sources||[right.source])].filter(Boolean),urls=[...(left.urls||[left.sourceUrl||left.url]),...(right.urls||[right.sourceUrl||right.url])].filter(url=>/^https:\/\//i.test(url||''));merged.sources=[...new Set(sources)];merged.source=merged.sources.join('; ');merged.urls=[...new Set(urls)];merged.url=merged.urls[0]||null;for(const field of ['headline','description','instruction','parameters','geocode','geometry'])if(!merged[field]&&right[field])merged[field]=right[field];return merged;}
function officialAlertFacts(alert){
 const supplied=String(alert.summary||alert.key_facts||'').trim();if(supplied)return supplied;
 const text=String(alert.description||'').split(/\n+/).map(line=>line.replace(/^\s*\*\s*/,'').trim()).filter(Boolean);
 const facts=text.filter(line=>!/^where\.{0,3}|^when\.{0,3}/i.test(line)&&/(what\.{0,3}|impact\.{0,3}|wind|gust|wave|sea|surf|flood|water|rain|snow|ice|visibility)/i.test(line));
 const cleaned=(facts.length?facts:text.slice(0,1)).map(line=>line.replace(/^(what|impacts?)\.{0,3}\s*/i,'').trim()).filter(Boolean);
 return [...new Set(cleaned)].slice(0,2).join(' ');
}
function officialAlertFullText(alert){return [...new Set([alert.headline,alert.description,alert.instruction].map(value=>String(value||'').trim()).filter(Boolean))];}
function officialAlertPresentation(alerts,at=Date.now()){
 const rows=[];for(const alert of Array.isArray(alerts)?alerts:[]){if(!alert||!alert.event)continue;const start=alert.effective?Date.parse(alert.effective):(alert.onset?Date.parse(alert.onset):null),end=firstValidAlertTime(alert.ends,alert.expires);if(alert.effective&&!Number.isFinite(Date.parse(alert.effective))||alert.onset&&!Number.isFinite(Date.parse(alert.onset))||end===null||start!==null&&!Number.isFinite(start)||start!==null&&start>at||end<=at)continue;const row={event:String(alert.event),kind:officialAlertKind(alert.event),validFrom:start,validThrough:end,area:String(alert.area||''),headline:String(alert.headline||''),description:String(alert.description||''),instruction:String(alert.instruction||''),source:String(alert.source||'National Weather Service'),sources:Array.isArray(alert.sources)?alert.sources:[String(alert.source||'National Weather Service')],productId:alert.product_id||alert.productId||null,identifier:alert.identifier||null,id:alert.id||null,geocode:alert.geocode,geometry:alert.geometry,parameters:alert.parameters,severity:alert.severity,urgency:alert.urgency,certainty:alert.certainty,category:alert.category,response:alert.response,status:alert.status,messageType:alert.messageType||alert.message_type,summary:alert.summary||alert.key_facts||'',url:/^https:\/\//i.test(alert.url||'')?alert.url:null,urls:(Array.isArray(alert.source_urls)?alert.source_urls:[alert.url]).filter(url=>/^https:\/\//i.test(url||''))};const match=rows.findIndex(existing=>sameOfficialAlert(existing,row));if(match<0)rows.push(row);else rows[match]=mergeOfficialAlert(rows[match],row);}
 return rows.sort((a,b)=>officialAlertRank(b)-officialAlertRank(a)||(a.validThrough||Infinity)-(b.validThrough||Infinity)||a.event.localeCompare(b.event));
}
function officialAlertCompact(rows){return (rows||[]).slice(0,2).map(row=>row.kind+': '+row.event+(row.validThrough?' through '+dayTime(row.validThrough)+' ET':'')).join(' · ');}
function windGustPresentation(wind,checkedAt=Date.now()){
 const value=Number(wind?.max_gust_24h_mph);if(Number.isFinite(value))return{value:Math.round(value)+' mph',detail:'NWS land forecast · next 24 hours'};
 const guidance=wind?.gust_guidance||{},checked=Date.parse(guidance.checked_at||'')||checkedAt;
 const detail=(guidance.message||'No gust value was published in the returned NWS hourly periods.')+' Checked '+dayTime(checked)+' ET.';
 return{value:'Unavailable',detail:'NWS land forecast · '+detail};
}
function portlandWaterPresentation(water,nextPeak){
 const validStation=String(water?.station||'')==='8418150',validDatum=String(water?.datum||'').toUpperCase()==='MLLW',validKind=String(water?.forecast_kind||'').toLowerCase()==='total-water guidance',thresholds=water?.thresholds_ft_mllw||{};
 if(!validStation||!validDatum||!validKind||Number(thresholds.minor)!==12||Number(thresholds.moderate)!==13||Number(thresholds.major)!==14)return{value:'Unavailable',detail:'Portland NOAA OFS total-water guidance is unavailable or its station/datum/threshold metadata is incomplete'};
 const value=Number(water?.forecast_peak_24h_ft??water?.forecast_peak_72h_ft??nextPeak?.v);if(!Number.isFinite(value))return{value:'Unavailable',detail:'NOAA OFS total-water guidance · Portland station 8418150 · MLLW'};
 const gap=12-value;return{value:value.toFixed(2)+' ft',detail:'NOAA OFS total-water guidance · Portland 8418150 · MLLW · '+Math.abs(gap).toFixed(2)+' ft '+(gap>=0?'below':'above')+' Minor Flood'};
}

function renderEventFocus(){
 const panel=$('stormModePanel');if(!panel)return;
 const eventState=normalizedEventState(),active=Boolean(eventState.show_focus);
 panel.hidden=!active;document.body.classList.toggle('hazard-active',active);document.body.classList.toggle('storm-mode',active);
 for(const level of ['green','yellow','orange','red'])document.body.classList.remove('hazard-severity-'+level);
 if(!active)return;
 const severity=hazardSeverity();document.body.classList.add('hazard-severity-'+severity.level);
 $('eventFocusTitle').textContent=eventDisplayTitle(eventState);
 $('eventFocusBadge').textContent=severity.label+' · '+(eventState.phase||'Active');
 const alertRows=officialAlertPresentation(eventState.official_alerts,now());
 $('eventFocusDescription').textContent=(eventState.summary||'SacoCast is highlighting the hazards most relevant to the next 72 hours.')+' Official NWS/NHC products remain authoritative.';
 const timing=eventState.event_timing||{},peakAt=Date.parse(timing.peak_at||''),hours=Number(timing.hours_until_peak);
 const peakNode=$('eventPeakSummary');
 if(peakNode){
  if(Number.isFinite(peakAt)){
   const timingLabel=String(timing.basis||'').toLowerCase().includes('compound coastal-impact')?'Peak coastal-impact window':'Key forecast time';
   const relative=Number.isFinite(hours)?(hours>0.5?timingLabel+' in '+Math.round(hours)+'h':hours>=-0.5?timingLabel+' is near now':timingLabel+' passed '+Math.abs(Math.round(hours))+'h ago'):'Peak timing available';
   peakNode.textContent=relative+' · '+dayTime(peakAt)+' ET';
  }else peakNode.textContent='Peak timing is unavailable from the current authoritative guidance.';
 }
 const coastal=eventState.coastal_impact||{},coverage=coastal.data_coverage||{};
 const coverageNode=$('eventDataCoverage');if(coverageNode)coverageNode.textContent=formatDataCoverage(coverage);
 const chips=$('hazardModeChips');chips.replaceChildren();
 for(const mode of hazardModeList()){const span=document.createElement('span');span.className='hazard-chip hazard-'+mode.code;span.textContent=mode.label;chips.append(span);}
  const officialRoot=$('eventOfficialAlerts');if(officialRoot){officialRoot.replaceChildren();for(const alert of alertRows.slice(0,4)){const card=document.createElement('article');card.className='event-official-alert event-official-alert--'+alert.kind.toLowerCase();const title=document.createElement('strong');title.textContent=alert.kind+': '+alert.event;const meta=document.createElement('span');meta.textContent=[alert.validFrom?'Effective '+dayTime(alert.validFrom)+' ET':'Effective now',alert.validThrough?'expires '+dayTime(alert.validThrough)+' ET':'expiration unavailable',alert.area,alert.sources?.join(' / ')||alert.source].filter(Boolean).join(' · ');card.append(title,meta);const facts=officialAlertFacts(alert);if(facts){const summary=document.createElement('p');summary.className='event-alert-summary';summary.textContent=facts;card.append(summary);}const fullText=officialAlertFullText(alert);if(fullText.length){const details=document.createElement('details');details.className='event-alert-full';const summary=document.createElement('summary');summary.textContent='Read full advisory text';const body=document.createElement('div');body.className='event-alert-fulltext';for(const text of fullText){const paragraph=document.createElement('p');paragraph.textContent=text;body.append(paragraph);}details.append(summary,body);card.append(details);}for(const url of (alert.urls||[]).slice(0,3)){const link=document.createElement('a');link.href=url;link.target='_blank';link.rel='noopener noreferrer';link.textContent='Open official NWS product ↗';card.append(link);}officialRoot.append(card);}window.SacoDisclosures?.init(officialRoot);}
 const reasonRoot=$('stormModeReasons');reasonRoot.replaceChildren();const reasons=[...(eventState.reasons||[])];
 for(const alert of eventState.official_alerts||[]){if(alert?.event)reasons.push('NWS '+alert.event);}
 for(const reason of [...new Set(reasons)].slice(0,6)){const span=document.createElement('span');span.textContent=reason;reasonRoot.append(span);}
 const why=$('eventWhyList');if(why){why.replaceChildren();const drivers=coastal.drivers||[];for(const driver of drivers.slice(0,6)){const row=document.createElement('div');row.className='event-why-row';const label=document.createElement('span');label.textContent=driver.label||'Driver';const value=document.createElement('strong');value.textContent=driver.value||'Available';const source=document.createElement('small');source.textContent=driver.source||'';row.append(label,value,source);why.append(row);}if(!drivers.length){const row=document.createElement('div');row.className='event-why-empty';row.textContent='This event is being driven by the active hazard signals shown above; no compound coastal-impact drivers are available.';why.append(row);}}
 const method=$('eventWhyMethod');if(method)method.textContent=coastal.method||'Impact level combines hazard-specific official guidance and available local observations. Official NWS/NHC products remain authoritative.';
 const metrics=$('eventFocusMetrics');metrics.replaceChildren();
 const h=sourceHazards(),codes=new Set(hazardModeList().map(m=>m.code)),{nextPeak}=currentStatus(),buoy=state.marine?.['44007']||{},snapshot=state.briefing?.current_snapshot||{},water=snapshot.water||{};
 if(codes.has('tropical')){const storm=h.tropical?.storms?.[0];metrics.append(eventMetric('Nearest NHC track',storm?fmtHaz(storm.min_forecast_track_distance_mi,0,' mi'):'--',storm?.label||'Official NHC storm'));}
 if(codes.has('coastal_flood')){const waterView=portlandWaterPresentation(water,nextPeak);metrics.append(eventMetric('Portland forecast peak',waterView.value,waterView.detail));}
 if(codes.has('high_surf'))metrics.append(eventMetric('Forecast surf',fmtHaz(h.surf?.max_surf_height_ft,0,' ft'),'NWS Coastal York Surf Zone Forecast'));
 if(codes.has('beach_hazard'))metrics.append(eventMetric('Rip current risk',h.surf?.rip_current_risk||'--','NWS Surf Zone Forecast'));
 if(codes.has('winter')){metrics.append(eventMetric('Snow next 24h',fmtHaz(h.winter?.snowfall_24h_in,1,' in'),'NWS grid guidance'));metrics.append(eventMetric('Snow next 72h',fmtHaz(h.winter?.snowfall_72h_in,1,' in'),'NWS grid guidance'));}
 if(codes.has('heavy_rain')||codes.has('flooding'))metrics.append(eventMetric('Rain next 24h',fmtHaz(h.rain?.qpf_24h_in,1,' in'),'NWS grid guidance'));
 if(codes.has('high_wind')||codes.has('winter')||codes.has('tropical')){const gustView=windGustPresentation(h.wind);metrics.append(eventMetric('Peak gust next 24h',gustView.value,gustView.detail));}
 if(codes.has('marine_hazard'))metrics.append(eventMetric('Buoy 44007 waves',Number.isFinite(buoy.wave_height_ft)?buoy.wave_height_ft.toFixed(1)+' ft':'--',Number.isFinite(buoy.gust_mph)?'gust '+Math.round(buoy.gust_mph)+' mph':'Measured offshore'));
 if(codes.has('extreme_cold')||codes.has('winter'))metrics.append(eventMetric('Low temperature next 24h',fmtHaz(h.cold?.min_temp_24h_f,0,'°F'),'NWS hourly guidance'));
 if(codes.has('coastal_impact')){const peak=coastal.peak_window||{},impact=coastal.impact||{};metrics.append(eventMetric('Coastal impact',impact.label||'--',hasNumericValue(impact.score)?'Score '+impact.score+'/100':'SacoCast synthesis'));if(hasNumericValue(peak.onshore_component_mph))metrics.append(eventMetric('Wind pushing toward shore',Math.round(peak.onshore_component_mph)+' mph',peak.forecast_wind_direction||'NWS hourly wind'));}
 const wave=coastal.wave_context||{};if(hasNumericValue(wave.power_proxy_kw_m)&&metrics.children.length<4)metrics.append(eventMetric('Wave energy estimate',Number(wave.power_proxy_kw_m).toFixed(1)+' kW/m','Estimated from latest NDBC wave height and dominant period'));
 const high=(state.highs.length?state.highs:highTides()).find(x=>x.t>=now()-10*60000);if(high&&metrics.children.length<4)metrics.append(eventMetric('Next high tide',fmtN(high.v)+' ft',dayTime(high.t)+' ET'));
 while(metrics.children.length>4)metrics.lastElementChild.remove();
 const context=$('eventWaterContext');if(context){const waterNote=water.forecast_context_note||'NOAA OFS total-water guidance is not tide-only; it is not a local flood-depth prediction.';const warning=alertRows.find(item=>item.kind==='Warning'&&/coastal flood|storm surge/i.test(item.event));const value=Number(water.forecast_peak_24h_ft??water.forecast_peak_72h_ft??nextPeak?.v);context.textContent=warning&&Number.isFinite(value)&&value<12?waterNote+' An active '+warning.event+' remains authoritative below the Portland gauge threshold; local waves, geometry and forecast uncertainty are separate.':waterNote;}
}
function renderImpactForecast(){
 const panel=$('impactTimelinePanel'),root=$('impactForecastTimeline');if(!panel||!root)return;
 const eventState=normalizedEventState(),rows=sourceHazards().hourly||[];panel.hidden=!(eventState.show_focus&&rows.length);if(panel.hidden)return;
 root.replaceChildren();const highs=state.highs.length?state.highs:highTides();
 const keyAt=Date.parse(eventState.event_timing?.peak_at||'');
 for(const row of rows){const when=Date.parse(row.start||'');if(!Number.isFinite(when))continue;const card=document.createElement('article');card.className='impact-forecast-card';if(Number.isFinite(keyAt)&&Math.abs(when-keyAt)<=90*60000)card.classList.add('peak-impact');const timeNode=document.createElement('strong');timeNode.textContent=dayTime(when)+' ET';card.append(timeNode);const primary=document.createElement('span');primary.className='impact-primary';primary.textContent=row.precip_type&&row.precip_type!=='Dry / Clouds'?row.precip_type:(row.summary||'Forecast');card.append(primary);const bits=[];if(Number.isFinite(row.temperature_f))bits.push(Math.round(row.temperature_f)+'°F');if(Number.isFinite(row.gust_mph))bits.push('gust '+Math.round(row.gust_mph)+' mph');else if(Number.isFinite(row.wind_mph))bits.push('wind '+Math.round(row.wind_mph)+' mph');if(Number.isFinite(row.precip_probability_pct))bits.push(Math.round(row.precip_probability_pct)+'% precip');const near=highs.find(high=>Math.abs(high.t-when)<=90*60000);if(near)bits.push('high tide '+fmtN(near.v)+' ft');const small=document.createElement('small');small.textContent=bits.join(' · ');card.append(small);root.append(card);}
}
function renderWinterPanel(){
 const panel=$('winterWeatherPanel');if(!panel)return;const h=sourceHazards(),winter=h.winter||{},active=hazardModeList().some(mode=>mode.code==='winter');panel.hidden=!active;if(!active)return;
 $('winterSnow24').textContent=fmtHaz(winter.snowfall_24h_in,1,' in');$('winterSnow72').textContent=fmtHaz(winter.snowfall_72h_in,1,' in');$('winterSnowRate').textContent=fmtHaz(winter.max_average_snow_rate_24h_in_hr,1,' in/hr');$('winterTemp').textContent=fmtHaz(h.cold?.min_temp_24h_f,0,'°F');$('winterGust').textContent=fmtHaz(h.wind?.max_gust_24h_mph,0,' mph');$('winterVisibility').textContent=fmtHaz(winter.min_visibility_24h_mi,1,' mi');$('winterTransition').textContent=winter.precip_transition_24h||'Precipitation-type guidance unavailable.';
 const root=$('winterAlerts');root.replaceChildren();const alerts=(h.alerts||[]).filter(alert=>/winter|blizzard|snow|ice|freezing/i.test(alert.event||''));if(!alerts.length){const span=document.createElement('span');span.textContent='No active NWS winter alert at the Saco coastal reference point.';root.append(span);}else for(const alert of alerts){const span=document.createElement('span');span.textContent=alert.event;root.append(span);}
}
function renderTropicalPanel(){
 const panel=$('tropicalPanel');if(!panel)return;const h=sourceHazards(),tropical=h.tropical||{},active=hazardModeList().some(mode=>mode.code==='tropical');panel.hidden=!active;if(!active)return;
 const root=$('tropicalStorms');root.replaceChildren(),storms=tropical.storms||[];$('tropicalHeading').textContent=(storms[0]?.label||'Tropical cyclone')+' outlook';
 if(!storms.length){const p=document.createElement('p');p.className='intel-note';p.textContent='A local tropical alert is active, but a matching NHC storm track is unavailable in the current snapshot.';root.append(p);}
 for(const storm of storms){const card=document.createElement('article');card.className='tropical-storm-card';const head=document.createElement('div');head.className='tropical-storm-head';const title=document.createElement('strong');title.textContent=storm.label||storm.name||'Tropical cyclone';const distance=document.createElement('span');distance.textContent=hasNumericValue(storm.min_forecast_track_distance_mi)?Math.round(storm.min_forecast_track_distance_mi)+' mi nearest forecast track':'Track distance unavailable';head.append(title,distance);card.append(head);const facts=document.createElement('p'),parts=[];if(hasNumericValue(storm.intensity_kt))parts.push(Math.round(storm.intensity_kt)+' kt');if(hasNumericValue(storm.pressure_mb))parts.push(Math.round(storm.pressure_mb)+' mb');if(storm.last_update){const t=Date.parse(storm.last_update);if(Number.isFinite(t))parts.push('NHC update '+dayTime(t)+' ET');}facts.textContent=parts.join(' · ');card.append(facts);const links=document.createElement('div');links.className='tropical-links';for(const [label,url] of [['Advisory',storm.public_advisory_url],['NHC graphics',storm.forecast_graphics_url],['Discussion',storm.forecast_discussion_url],['Earliest wind-arrival guidance',storm.earliest_arrival_guidance_url]]){if(!/^https:\/\//i.test(url||''))continue;const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=label+' ↗';links.append(a);}card.append(links);root.append(card);}
 const wind=h.wind||{};$('tropicalLocalContext').textContent='Local NWS hourly guidance peaks at '+fmtHaz(wind.max_gust_24h_mph,0,' mph')+' gust in the next 24 hours. NHC track graphics describe cyclone-center uncertainty; local impacts can occur well away from the center.';
}
function renderEventBriefingExtras(){
 const briefing=state.briefing?.event_briefing,recent=state.briefing?.recent_event;if(!briefing&&!recent)return;const active=Boolean(briefing?.active),recentActive=Boolean(!active&&recent?.active),row=$('briefEventRow'),section=$('briefEventSection');row.hidden=true;
 if(active){
  $('briefHeading').textContent=briefing.title||'Event Briefing';$('briefModalTitle').textContent='Southern Maine '+(briefing.title||'Event Briefing');$('briefEventLabel').textContent='Event status';
  const primary=state.briefing?.event_state?.primary_display,modes=Array.isArray(briefing.modes)&&briefing.modes.length?briefing.modes:(state.briefing?.event_state?.active_hazards||[]),others=[...new Set(modes.filter(mode=>mode.code!=='coastal_impact').map(mode=>mode.label).filter(label=>label&&label!==primary))];
  const alertRows=officialAlertPresentation(state.briefing?.event_state?.official_alerts,now()),alertText=officialAlertCompact(alertRows);row.hidden=true;$('briefEventLabel').textContent='Event status';
  $('briefEvent').textContent=others.length?'Additional active hazards: '+others.join(', ')+'.':'See the full briefing for supporting event details.';
  const detail=[alertText?alertRows.slice(0,4).map(item=>item.kind+': '+item.event+(item.validThrough?' through '+dayTime(item.validThrough)+' ET':'')+(item.area?' · '+item.area:'')).join(' '):'',others.length?'Other active hazards: '+others.join(', ')+'.':''].filter(Boolean).join(' ');
  $('briefFullEvent').textContent=detail;section.hidden=!detail;
 }
 else if(recentActive){$('briefHeading').textContent='Coastal Briefing';$('briefModalTitle').textContent='Southern Maine coastal briefing';$('briefEventLabel').textContent='Recent event';$('briefEvent').textContent=recent.summary;$('briefFullEvent').textContent=recent.summary;section.hidden=false;}
 else{$('briefHeading').textContent='Coastal Briefing';$('briefModalTitle').textContent='Southern Maine coastal briefing';section.hidden=true;}
}
if(typeof module!=='undefined'&&module.exports)module.exports={officialAlertPresentation,officialAlertCompact,windGustPresentation,portlandWaterPresentation};
function renderHazards(){renderEventFocus();renderImpactForecast();renderWinterPanel();renderTropicalPanel();renderEventBriefingExtras();}
async function loadHazards(){if(state.hazardsFetchedAt&&now()-state.hazardsFetchedAt<4*60000&&state.hazardsPublicationId===getDataDeliveryStatus().publicationId){renderHazards();return;}try{const data=await getGeneratedJSON('data/hazards.json',12000);if(data?.schema_version!==1)throw new Error('Unexpected hazard snapshot schema');const generated=Date.parse(data.generated_at||'');if(Number.isFinite(generated)&&now()-generated>45*60000)throw new Error('Hazard snapshot is stale');state.hazards=data;state.hazardsPublicationId=getDataDeliveryStatus().publicationId;state.hazardsError=null;state.hazardsFetchedAt=now();health('healthHazards',true,'Connected');}catch(err){state.hazardsError=String(err?.message||err);console.warn('Adaptive hazard feed:',err);health('healthHazards',false,'Unavailable');}renderHazards();if(typeof renderHighWaterWindows==='function')renderHighWaterWindows();}
