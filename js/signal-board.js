'use strict';

/*
 * Decision-first Signal Board candidate.
 *
 * This module is deliberately pure at its contract boundary: source values are
 * normalized, time windows are fixed to `at`, and every claim keeps its source
 * role. It does not fetch data and it does not infer local property impacts.
 */
const SIGNAL_BOARD_THRESHOLDS=Object.freeze({minor:12,moderate:13,major:14});
const SIGNAL_BOARD_ROLES=Object.freeze({
  observation:'NOAA Portland gauge observation',
  tide:'NOAA astronomical tide prediction',
  model:'NOAA operational model guidance',
  forecast:'NWS official forecast guidance',
  alert:'NWS official alert',
  history:'Captured historical evidence',
  anecdotal:'Public/anecdotal report (context only)'
});
const SIGNAL_HOUR=3600000;

function signalNumber(value){
  if(value===null||value===undefined||value==='')return null;
  if(typeof value==='boolean')return null;
  if(typeof value!=='number'&&typeof value!=='string')return null;
  const text=typeof value==='string'?value.trim():value;
  if(text==='')return null;
  const number=typeof text==='number'?text:Number(text);
  return Number.isFinite(number)?number:null;
}
function signalTime(value){
  if(value instanceof Date)return Number.isFinite(value.getTime())?value.getTime():null;
  if(typeof value==='number')return Number.isFinite(value)?value:null;
  const text=String(value||'').trim();
  if(!text)return null;
  const time=Date.parse(text);
  return Number.isFinite(time)?time:null;
}
function signalFreshness(value,at,maxAgeMs){
  const time=signalTime(value);
  if(time===null)return{status:'missing',time:null,age:null};
  const age=at-time;
  if(age< -10*60000)return{status:'future',time,age};
  if(age>maxAgeMs)return{status:'stale',time,age};
  return{status:'available',time,age};
}
function signalStatusLabel(status){
  return({available:'Supported',missing:'Missing',stale:'Stale',malformed:'Malformed',future:'Future-dated',contradictory:'Contradictory',unavailable:'Unavailable'}[status]||'Unknown');
}
function signalThresholdBand(value){
  const number=signalNumber(value);
  if(number===null)return{key:'unknown',label:'Unknown',threshold:null};
  if(number>=SIGNAL_BOARD_THRESHOLDS.major)return{key:'major',label:'Major Flood threshold or higher',threshold:'major'};
  if(number>=SIGNAL_BOARD_THRESHOLDS.moderate)return{key:'moderate',label:'Moderate Flood threshold or higher',threshold:'moderate'};
  if(number>=SIGNAL_BOARD_THRESHOLDS.minor)return{key:'minor',label:'Minor Flood threshold or higher',threshold:'minor'};
  return{key:'below_minor',label:'Below Minor Flood threshold',threshold:'minor'};
}
function signalFt(value){const number=signalNumber(value);return number===null?'Unavailable':number.toFixed(2)+' ft MLLW';}
function signalTimeLabel(value){
  const time=signalTime(value);if(time===null)return'Time unavailable';
  return new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}).format(time)+' ET';
}
function signalWindowPeak(rows,start,end){
  const valid=rows.filter(row=>row.t>start&&row.t<=end&&row.v!==null);
  return valid.reduce((best,row)=>!best||row.v>best.v?row:best,null);
}
function signalNormalizeForecast(rows){
  if(!Array.isArray(rows))return{rows:[],malformed:true};
  let malformed=false;
  const valid=[];
  for(const row of rows){
    if(!row||typeof row!=='object'){malformed=true;continue;}
    const t=signalTime(row.t??row.time??row.at),v=signalNumber(row.v??row.value??row.water_level_ft);
    if(t===null||v===null){malformed=true;continue;}
    valid.push({t,v,source:row.source||SIGNAL_BOARD_ROLES.model});
  }
  valid.sort((a,b)=>a.t-b.t);
  const contradictory=[];
  for(let i=1;i<valid.length;i++)if(valid[i].t===valid[i-1].t&&Math.abs(valid[i].v-valid[i-1].v)>0.2)contradictory.push(valid[i].t);
  return{rows:valid,malformed,contradictory};
}
function signalNormalizeSeries(rows){
  if(!Array.isArray(rows))return{rows:[],malformed:false,contradictory:[],missing:true};
  let malformed=false;
  const valid=[];
  for(const row of rows){
    if(!row||typeof row!=='object'){malformed=true;continue;}
    const t=signalTime(row.t??row.time??row.at),v=signalNumber(row.v??row.value??row.water_level_ft);
    if(t===null||v===null){malformed=true;continue;}
    valid.push({t,v});
  }
  valid.sort((a,b)=>a.t-b.t);
  const contradictory=[];
  for(let i=1;i<valid.length;i++)if(valid[i].t===valid[i-1].t&&Math.abs(valid[i].v-valid[i-1].v)>0.2)contradictory.push(valid[i].t);
  return{rows:valid,malformed,contradictory,missing:!rows.length};
}
function signalQualityStatus(rows,error){
  if(error)return'unavailable';
  if(rows.missing)return'missing';
  if(rows.contradictory.length)return'contradictory';
  if(rows.malformed)return'malformed';
  return'available';
}
function signalObservationQuality(rows,error,at){
  const normalized=signalNormalizeSeries(rows);
  const future=normalized.rows.some(row=>row.t>at+10*60000);
  const status=error?'unavailable':normalized.missing?'missing':normalized.malformed?'malformed':future?'future':normalized.contradictory.length?'contradictory':'available';
  return{...normalized,rows:normalized.rows.filter(row=>row.t<=at+10*60000),future,status};
}
function signalSnapshotPeak(briefing,key,at,windowHours){
  const snapshot=briefing?.current_snapshot?.water||{};
  const value=signalNumber(snapshot[key+'_ft']??briefing?.[key]?.peak_ft);
  const time=signalTime(snapshot[key+'_time']??briefing?.[key]?.peak_time);
  if(value===null||time===null||time<=at||time>at+windowHours*SIGNAL_HOUR)return null;
  return{t:time,v:value,source:SIGNAL_BOARD_ROLES.model};
}
function signalFixedComparison(briefing,at){
  const comparison=briefing?.forecast_change_24h?.comparison;
  if(!comparison||typeof comparison!=='object')return{status:'missing',previous:null,current:null,delta:null};
  const previous=signalNumber(comparison.previous_peak_ft),current=signalNumber(comparison.current_peak_ft);
  const previousAt=signalTime(comparison.previous_snapshot_at??comparison.baseline_at),currentAt=signalTime(comparison.current_snapshot_at??briefing.current_snapshot?.snapshot_at);
  if(previous===null||current===null||previousAt===null||currentAt===null)return{status:'malformed',previous:null,current:null,delta:null};
  const fixed=Math.abs((at-24*SIGNAL_HOUR)-previousAt)<=3.1*SIGNAL_HOUR&&currentAt>=at-45*60000&&currentAt<=at+10*60000;
  if(!fixed)return{status:'missing',previous:null,current:null,delta:null};
  return{status:'available',previous,current,delta:Math.round((current-previous)*100)/100,previousAt,currentAt,source:SIGNAL_BOARD_ROLES.history};
}
function signalAlertRows(input){
  if(input.alertError)return{status:'unavailable',rows:[]};
  const rows=input.alerts??input.briefing?.alerts??input.briefing?.current_snapshot?.alerts;
  if(rows===undefined||rows===null)return{status:'missing',rows:[]};
  if(!Array.isArray(rows))return{status:'malformed',rows:[]};
  if(!rows.length&&input.alertsFetched===false)return{status:'missing',rows:[]};
  const valid=[];let malformed=false;
  for(const row of rows){
    const properties=row?.properties&&typeof row.properties==='object'?row.properties:{};
    const event=row?.event||row?.title||properties.event||properties.title;
    if(!row||typeof row!=='object'||!String(event||'').trim()){malformed=true;continue;}
    const url=String(row.url||row.link||row.id||properties.url||properties.link||properties['@id']||'');
    valid.push({event:String(event),url:/^https?:\/\//i.test(url)?url:null,source:SIGNAL_BOARD_ROLES.alert});
  }
  valid.sort((a,b)=>a.event.localeCompare(b.event)||String(a.url||'').localeCompare(String(b.url||'')));
  return{status:malformed?'malformed':'available',rows:valid};
}
function signalCurrent(input,at){
  const snapshot=input.briefing?.current_snapshot?.water||{};
  const observationQuality=signalObservationQuality(input.observations,input.observationError,at);
  const valid=observationQuality.rows;
  const latest=valid.at(-1);
  if(latest){
    const freshness=signalFreshness(latest.t,at,45*60000);
    const snapshotValue=signalNumber(snapshot.latest_observed_ft),snapshotAt=signalTime(snapshot.latest_observed_at);
    const contradiction=snapshotValue!==null&&snapshotAt!==null&&Math.abs(snapshotValue-latest.v)>0.25&&Math.abs(snapshotAt-latest.t)<=2*SIGNAL_HOUR;
    return{value:latest.v,at:latest.t,status:observationQuality.status==='available'?freshness.status:observationQuality.status,quality:observationQuality.status,source:SIGNAL_BOARD_ROLES.observation,contradictory:contradiction,feedContradictory:observationQuality.contradictory.length>0,snapshotValue,snapshotAt};
  }
  const value=signalNumber(snapshot.latest_observed_ft),time=signalTime(snapshot.latest_observed_at),freshness=signalFreshness(time,at,45*60000);
  const displayStatus=observationQuality.status==='available'||(observationQuality.status==='missing'&&freshness.status==='stale')?(value===null?(time===null?'missing':'malformed'):freshness.status):observationQuality.status;
  return{value,at:time,status:displayStatus,quality:observationQuality.status,source:SIGNAL_BOARD_ROLES.observation,contradictory:false,feedContradictory:observationQuality.contradictory.length>0,snapshotValue:value,snapshotAt:time};
}
function signalDrivers(input,current,forecast24,forecast72){
  const drivers=[];
  if(current.value!==null)drivers.push({label:'Portland measured water',detail:signalFt(current.value),role:SIGNAL_BOARD_ROLES.observation});
  const tide=input.tide;
  if(Array.isArray(tide)&&current.at!==null){
    const candidates=tide.map(row=>({t:signalTime(row?.t),v:signalNumber(row?.v)})).filter(row=>row.t!==null&&row.v!==null).sort((a,b)=>Math.abs(a.t-current.at)-Math.abs(b.t-current.at));
    const nearest=candidates[0];
    if(nearest&&Math.abs(nearest.t-current.at)<=12*60000)drivers.push({label:'Astronomical tide at the observation',detail:signalFt(nearest.v),role:SIGNAL_BOARD_ROLES.tide});
  }
  if(forecast24.peak)drivers.push({label:'Next 24-hour model peak',detail:signalFt(forecast24.peak.v),role:SIGNAL_BOARD_ROLES.model});
  if(forecast72.peak&&(!forecast24.peak||forecast72.peak.t!==forecast24.peak.t))drivers.push({label:'Next 72-hour model peak',detail:signalFt(forecast72.peak.v),role:SIGNAL_BOARD_ROLES.model});
  const modes=input.briefing?.current_snapshot?.event_state?.active_hazards;
  if(Array.isArray(modes))for(const mode of modes.slice(0,3))if(mode?.label)drivers.push({label:String(mode.label),detail:'Official hazard guidance',role:SIGNAL_BOARD_ROLES.forecast});
  return drivers;
}
function signalProvenance(at,current,comparison,forecast24,forecast72,quality){
  return{
    evaluation_at:at,
    observation_at:current.at,
    fixed_baseline_at:comparison.previousAt??null,
    comparison_current_at:comparison.currentAt??null,
    forecast_windows:{
      next24:{start_exclusive:at,end_inclusive:at+24*SIGNAL_HOUR},
      next72:{start_exclusive:at,end_inclusive:at+72*SIGNAL_HOUR}
    },
    quality:[
      {key:'observation',label:'Portland gauge observation',role:SIGNAL_BOARD_ROLES.observation,status:quality.observation,at:current.at},
      {key:'tide',label:'Astronomical tide prediction',role:SIGNAL_BOARD_ROLES.tide,status:quality.tide,at:current.at},
      {key:'model',label:'Operational model guidance',role:SIGNAL_BOARD_ROLES.model,status:quality.model,at:null},
      {key:'briefing',label:'Published briefing snapshot',role:SIGNAL_BOARD_ROLES.history,status:quality.briefing,at:null},
      {key:'comparison',label:'Fixed 24-hour comparison',role:SIGNAL_BOARD_ROLES.history,status:quality.comparison,at:comparison.previousAt},
      {key:'alerts',label:'Official NWS alerts',role:SIGNAL_BOARD_ROLES.alert,status:quality.alerts,at:null}
    ]
  };
}
function buildSignalBoard(input={},at){
  at=signalTime(at??input.at)??Date.now();
  const briefing=input.briefing&&typeof input.briefing==='object'?input.briefing:{};
  const lastKnownGood=input.lastKnownGood?.briefing&&typeof input.lastKnownGood.briefing==='object'?input.lastKnownGood.briefing:(input.lastKnownGood&&typeof input.lastKnownGood==='object'?input.lastKnownGood:{});
  const briefingNeedsFallback=!briefing.current_snapshot||!briefing.forecast_change_24h;
  const sourceBriefing=briefingNeedsFallback&&lastKnownGood.current_snapshot?lastKnownGood:(briefing.current_snapshot||briefing.generated_at?briefing:lastKnownGood);
  const current=signalCurrent({briefing:sourceBriefing,observations:input.observations,observationError:input.observationError},at);
  const normalized=signalNormalizeForecast(input.forecast);
  const usable=normalized.rows.filter(row=>row.t>at&&row.t<=at+72*SIGNAL_HOUR);
  const snapshotGenerated=signalTime(sourceBriefing.current_snapshot?.snapshot_at);
  const snapshotFreshness=signalFreshness(snapshotGenerated,at,45*60000);
  const tideQuality=signalQualityStatus(signalNormalizeSeries(input.tide),input.tideError);
  const observationQuality=current.quality;
  const modelQuality=input.modelError?(/contradict/i.test(String(input.modelError))?'contradictory':'unavailable'):(normalized.malformed?'malformed':normalized.rows.length?'available':'missing');
  const forecast24={peak:signalWindowPeak(usable,at,at+24*SIGNAL_HOUR),status:'available'};
  const forecast72={peak:signalWindowPeak(usable,at,at+72*SIGNAL_HOUR),status:'available'};
  if(!forecast24.peak)forecast24.peak=signalSnapshotPeak(sourceBriefing,'forecast_peak_24h',at,24);
  if(!forecast72.peak)forecast72.peak=signalSnapshotPeak(sourceBriefing,'forecast_peak_72h',at,72);
  if(normalized.malformed){forecast24.status='malformed';forecast72.status='malformed';}
  if(!forecast24.peak&&forecast24.status==='available')forecast24.status='missing';
  if(!forecast72.peak&&forecast72.status==='available')forecast72.status='missing';
  if((!usable.length||snapshotFreshness.status==='stale')&&forecast24.peak&&forecast24.status==='available')forecast24.status=snapshotFreshness.status==='stale'?'stale':'available';
  if((!usable.length||snapshotFreshness.status==='stale')&&forecast72.peak&&forecast72.status==='available')forecast72.status=snapshotFreshness.status==='stale'?'stale':'available';
  if(modelQuality!=='available'){
    forecast24.status=modelQuality;
    forecast72.status=modelQuality;
  }
  const comparison=signalFixedComparison(sourceBriefing,at);
  const alerts=signalAlertRows(input);
  const contradictions=[];
  if(current.contradictory)contradictions.push('The live observation and captured current snapshot disagree by more than 0.25 ft.');
  if(current.feedContradictory)contradictions.push('The observation feed contains conflicting values for the same timestamp.');
  if(tideQuality==='contradictory')contradictions.push('The tide prediction feed contains conflicting values for the same timestamp.');
  if(normalized.contradictory.length)contradictions.push('Model guidance contains conflicting values for the same timestamp.');
  if(/contradict/i.test(String(input.modelError||'')))contradictions.push('The model decoder rejected contradictory values for the same timestamp.');
  const lkg=/last-known-good/i.test(String(input.deliveryMode||''));
  const statuses=[current.status,current.quality,forecast24.status,forecast72.status,comparison.status,alerts.status,snapshotFreshness.status,tideQuality,modelQuality,...(input.briefingError?['unavailable']:[]),...(lkg?['stale']:[])];
  let state='SUPPORTED';
  if(contradictions.length)state='MIXED EVIDENCE';
  else if(current.value===null&&forecast24.peak===null&&forecast72.peak===null)state='UNKNOWN';
  else if(statuses.some(status=>!['available'].includes(status)))state='LIMITED DATA';
  const currentBand=signalThresholdBand(current.value),next24Band=signalThresholdBand(forecast24.peak?.v),next72Band=signalThresholdBand(forecast72.peak?.v);
  const alertText=alerts.status==='available'?(alerts.rows.length?alerts.rows.map(row=>row.event).join(', '):'No active official NWS alert returned for this reference point.'):'Official alert status is '+signalStatusLabel(alerts.status).toLowerCase()+'.';
  let conclusion;
  if(state==='MIXED EVIDENCE')conclusion='Sources disagree, so this board withholds an all-clear. Check the official source links before acting.';
  else if(state==='UNKNOWN')conclusion='There is not enough valid current or forecast data to characterize coastal conditions. Unknown is not an all-clear.';
  else if(state==='LIMITED DATA')conclusion=current.value!==null?`Portland measured water is ${signalFt(current.value)} (${currentBand.label}), but one or more supporting windows or sources are incomplete. Treat this as limited data, not an all-clear.`:'The available coastal signals are incomplete. Forecast or alert status cannot be used as an all-clear.';
  else conclusion=`Portland measured water is ${signalFt(current.value)} (${currentBand.label}). Model guidance peaks near ${signalFt(forecast72.peak.v)} within the next 72 hours; ${alertText}`;
  return{
    schema_version:1,state,display_state:state,conclusion,
    current:{...current,band:currentBand,label:current.value===null?'Current Portland gauge unavailable':signalFt(current.value)+' · '+currentBand.label},
    comparison24:{...comparison,label:comparison.status==='available'?(comparison.delta>=0?'+':'')+comparison.delta.toFixed(2)+' ft versus fixed 24-hour baseline':'Fixed 24-hour comparison '+signalStatusLabel(comparison.status).toLowerCase()},
    forecast24:{...forecast24,band:next24Band,label:forecast24.peak?signalFt(forecast24.peak.v)+' · '+signalTimeLabel(forecast24.peak.t):'Next 24-hour forecast unavailable'},
    forecast72:{...forecast72,band:next72Band,label:forecast72.peak?signalFt(forecast72.peak.v)+' · '+signalTimeLabel(forecast72.peak.t):'Next 72-hour forecast unavailable'},
    alerts,drivers:signalDrivers({briefing:sourceBriefing,tide:input.tide},current,forecast24,forecast72),
    source_roles:[SIGNAL_BOARD_ROLES.observation,SIGNAL_BOARD_ROLES.tide,SIGNAL_BOARD_ROLES.model,SIGNAL_BOARD_ROLES.forecast,SIGNAL_BOARD_ROLES.alert,SIGNAL_BOARD_ROLES.history,SIGNAL_BOARD_ROLES.anecdotal],
    notes:['Portland thresholds are Minor 12.0 ft, Moderate 13.0 ft, Major 14.0 ft MLLW.','Camp Ellis RR9 retains its source-native total-water meaning; it is not converted into a Portland threshold or a local impact rule.','Public/anecdotal reports are context only and never determine the status.','Local property, road, closure, routing, splashover and overwash claims are outside this candidate.',...(lkg?['Data delivery is using browser/session last-known-good data; treat freshness and source availability as degraded.']:[])],
    evaluation_at:at,
    quality:{observation:observationQuality,tide:tideQuality,model:modelQuality,briefing:input.briefingError?'unavailable':snapshotFreshness.status,comparison:comparison.status,alerts:alerts.status},
    provenance:signalProvenance(at,current,comparison,forecast24,forecast72,{observation:observationQuality,tide:tideQuality,model:modelQuality,briefing:input.briefingError?'unavailable':snapshotFreshness.status,comparison:comparison.status,alerts:alerts.status}),
    freshness:{briefing:snapshotFreshness,observation:signalFreshness(current.at,at,45*60000)},
    contradictions
  };
}

function signalBoardInputFromState(at=Date.now(),deliveryModeOverride=null){
  const briefing=typeof state!=='undefined'?state.briefing:null;
  const delivery=typeof getDataDeliveryStatus==='function'?getDataDeliveryStatus():{};
  return{at,briefing,lastKnownGood:typeof state!=='undefined'?state.lastKnownGood:null,observations:typeof state!=='undefined'?state.obs:[],forecast:typeof state!=='undefined'?state.model:[],tide:typeof state!=='undefined'?state.pred:[],alerts:typeof state!=='undefined'?state.alerts:[],alertsFetched:typeof state!=='undefined'?Boolean(state.lastFetched?.alerts):false,observationError:typeof state!=='undefined'?state.errors?.observed:null,tideError:typeof state!=='undefined'?state.errors?.predicted:null,briefingError:typeof state!=='undefined'?state.briefingError:null,alertError:typeof state!=='undefined'?state.errors?.alerts:null,modelError:typeof state!=='undefined'?state.errors?.model:null,deliveryMode:deliveryModeOverride||delivery.mode};
}
function renderSignalBoard(at=Date.now(),deliveryModeOverride=null){
  const root=typeof $==='function'?$('signalBoard'):null;if(!root||typeof buildSignalBoard!=='function')return null;
  const board=buildSignalBoard(signalBoardInputFromState(at,deliveryModeOverride),at);
  root.dataset.state=board.state.toLowerCase().replace(/\s+/g,'-');
  const stateNode=$('signalBoardState'),conclusion=$('signalBoardConclusion'),comparison=$('signalBoardComparison'),current=$('signalBoardCurrent'),next24=$('signalBoardNext24'),next72=$('signalBoardNext72'),alerts=$('signalBoardAlerts'),drivers=$('signalBoardDrivers'),sources=$('signalBoardSources'),notes=$('signalBoardNotes'),quality=$('signalBoardQuality'),provenance=$('signalBoardProvenance'),updated=$('signalBoardUpdated');
  if(stateNode){stateNode.textContent=board.display_state;stateNode.className='signal-board-state signal-board-state--'+board.state.toLowerCase().replace(/\s+/g,'-');}
  if(conclusion)conclusion.textContent=board.conclusion;
  if(current)current.textContent=board.current.label+' · '+signalStatusLabel(board.current.status);
  if(comparison)comparison.textContent=board.comparison24.label;
  if(next24)next24.textContent=board.forecast24.label+' · '+signalStatusLabel(board.forecast24.status);
  if(next72)next72.textContent=board.forecast72.label+' · '+signalStatusLabel(board.forecast72.status);
  if(alerts){alerts.replaceChildren();if(board.alerts.rows.length)for(const alert of board.alerts.rows){const item=alert.url?document.createElement('a'):document.createElement('span');item.textContent=alert.event+(alert.url?' ↗':'');if(alert.url){item.href=alert.url;item.target='_blank';item.rel='noopener noreferrer';}alerts.append(item);}else alerts.textContent=board.alerts.status==='available'?'No active official NWS alert returned for this reference point.':'Official alert status is '+signalStatusLabel(board.alerts.status).toLowerCase()+'.';}
  if(drivers){drivers.replaceChildren();for(const driver of board.drivers){const item=document.createElement('li');item.innerHTML='<strong></strong><span></span><small></small>';item.querySelector('strong').textContent=driver.label;item.querySelector('span').textContent=driver.detail;item.querySelector('small').textContent=driver.role;drivers.append(item);}}
  if(sources){sources.replaceChildren();for(const role of board.source_roles){const item=document.createElement('li');item.textContent=role;sources.append(item);}}
  if(notes){notes.replaceChildren();for(const note of board.notes){const item=document.createElement('li');item.textContent=note;notes.append(item);}}
  if(quality){quality.replaceChildren();for(const row of board.provenance.quality){const item=document.createElement('li');item.textContent=row.label+' · '+signalStatusLabel(row.status)+(row.at?' · '+signalTimeLabel(row.at):'');quality.append(item);}}
  if(provenance){provenance.replaceChildren();const rows=[['Evaluation anchor',board.evaluation_at],['Next 24h window',board.provenance.forecast_windows.next24.start_exclusive,board.provenance.forecast_windows.next24.end_inclusive],['Next 72h window',board.provenance.forecast_windows.next72.start_exclusive,board.provenance.forecast_windows.next72.end_inclusive],['Fixed baseline',board.provenance.fixed_baseline_at],['Comparison current',board.provenance.comparison_current_at]];provenance.dataset.evaluationAt=new Date(board.evaluation_at).toISOString();provenance.dataset.comparisonCurrentAt=board.provenance.comparison_current_at?new Date(board.provenance.comparison_current_at).toISOString():'';for(const [label,start,end] of rows){const item=document.createElement('li');item.append(label+' · ');if(start){const first=document.createElement('time');first.dateTime=new Date(start).toISOString();first.textContent=signalTimeLabel(start);item.append(first);}else item.append('Unavailable');if(end){item.append(' < t ≤ ');const last=document.createElement('time');last.dateTime=new Date(end).toISOString();last.textContent=signalTimeLabel(end);item.append(last);}provenance.append(item);}}
  if(updated)updated.textContent='Fixed windows · evaluated '+signalTimeLabel(at);
  return board;
}

if(typeof module!=='undefined'&&module.exports)module.exports={buildSignalBoard,signalThresholdBand,signalFreshness,signalFixedComparison,signalTime,signalNumber,SIGNAL_BOARD_THRESHOLDS,SIGNAL_BOARD_ROLES};
