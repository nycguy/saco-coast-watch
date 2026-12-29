'use strict';
const NWS_ALERT_FRESH_MS=5*60*1000;
const NWS_SEVERITY_RANK=Object.freeze({Extreme:4,Severe:3,Moderate:2,Minor:1});
const NWS_SEVERITY_CLASS=Object.freeze({Extreme:'extreme',Severe:'severe',Moderate:'moderate',Minor:'minor'});
const alertProductRank=event=>{const text=String(event||'').toLowerCase();return /warning/.test(text)?4:/watch/.test(text)?3:/advisory/.test(text)?2:/statement/.test(text)?1:0;};
function validAlertTime(value){if(typeof value!=='string'||!value.trim())return null;const result=Date.parse(value);return Number.isFinite(result)?result:null;}
function assessNwsAlertFeed(data,{nowMs=Date.now(),fetchedAtMs=null,error=null,maxAgeMs=NWS_ALERT_FRESH_MS}={}){
 if(error)return{status:'unavailable',alerts:[],severity:null,reason:'The NWS alert feed could not be retrieved.'};
 if(!Number.isFinite(fetchedAtMs)||nowMs-fetchedAtMs< -10*60*1000||nowMs-fetchedAtMs>maxAgeMs)return{status:'unavailable',alerts:[],severity:null,reason:'The last successful NWS alert check is stale.'};
 if(!data||!Array.isArray(data.features))return{status:'unavailable',alerts:[],severity:null,reason:'The NWS response did not contain a valid alert list.'};
 const active=[];
 for(const feature of data.features){
  const p=feature?.properties;
  if(!p||typeof p!=='object'||Array.isArray(p))return{status:'unavailable',alerts:[],severity:null,reason:'The NWS response contained a malformed alert.'};
  const messageType=String(p.messageType||'').toLowerCase(),status=String(p.status||'').toLowerCase();
  if(messageType==='cancel'||status==='canceled'||status==='cancelled')continue;
  const ends=validAlertTime(p.ends)||validAlertTime(p.expires),messageExpires=validAlertTime(p.expires);
  if(!ends)return{status:'unavailable',alerts:[],severity:null,reason:'An NWS alert had no valid expiration time.'};
  const effective=p.effective?validAlertTime(p.effective):(p.onset?validAlertTime(p.onset):null);
  if((p.effective&&!validAlertTime(p.effective))||(p.onset&&!validAlertTime(p.onset)))return{status:'unavailable',alerts:[],severity:null,reason:'An NWS alert had an invalid start time.'};
  if(ends<=nowMs||(effective&&effective>nowMs))continue;
  const raw=typeof p.severity==='string'?p.severity.trim():'';
  const severity=Object.keys(NWS_SEVERITY_RANK).find(value=>value.toLowerCase()===raw.toLowerCase())||null;
  active.push({feature,properties:p,severity,rank:severity?NWS_SEVERITY_RANK[severity]:0,ends,messageExpires,effective:effective||0});
 }
 active.sort((a,b)=>alertProductRank(b.properties.event)-alertProductRank(a.properties.event)||b.rank-a.rank||a.effective-b.effective||String(a.properties.event||'').localeCompare(String(b.properties.event||'')));
 const severity=active.reduce((highest,item)=>item.rank>highest.rank?item:highest,{rank:0,severity:null}).severity;
 return{status:active.length?'active':'none',alerts:active,severity,reason:''};
}
function alertPresentationText(value){return String(value||'').replace(/\s+/g,' ').trim().toLowerCase();}
function alertPresentationStable(value){if(Array.isArray(value))return value.map(alertPresentationStable).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));if(value&&typeof value==='object')return Object.keys(value).sort().reduce((out,key)=>{out[key]=alertPresentationStable(value[key]);return out;},{});return value;}
function alertPresentationRow(item){
 const p=item?.properties||item||{},feature=item?.feature||{};
 const start=Number.isFinite(item?.effective)?item.effective:Date.parse(p.effective||p.onset||p.validFrom||'');
 const end=Number.isFinite(item?.ends)?item.ends:Date.parse(p.ends||p.expires||p.validThrough||'');
 const candidate=p.product_id||p.productId||p.identifier||p.id||'';
 const productId=/^https?:\/\//i.test(String(candidate))?'':candidate;
 return{event:p.event||'',validFrom:Number.isFinite(start)?start:null,validThrough:Number.isFinite(end)?end:null,productId,area:p.areaDesc||p.area||'',geocode:p.geocode,geometry:feature.geometry||p.geometry,headline:p.headline||'',description:p.description||'',instruction:p.instruction||'',severity:p.severity,urgency:p.urgency,certainty:p.certainty,category:p.category,response:p.response,status:p.status,messageType:p.messageType||p.message_type,parameters:p.parameters};
}
function alertPresentationCoverage(row){return{area:alertPresentationText(row.area),geocode:JSON.stringify(alertPresentationStable(row.geocode||'')),geometry:JSON.stringify(alertPresentationStable(row.geometry||''))};}
function alertPresentationCoverageConflicts(left,right){const a=alertPresentationCoverage(left),b=alertPresentationCoverage(right);return Boolean(a.area&&b.area&&a.area!==b.area||a.geocode!=='""'&&b.geocode!=='""'&&a.geocode!==b.geocode||a.geometry!=='""'&&b.geometry!=='""'&&a.geometry!==b.geometry);}
function alertPresentationCoverageMatches(left,right){const a=alertPresentationCoverage(left),b=alertPresentationCoverage(right);return !alertPresentationCoverageConflicts(left,right)&&Boolean(a.area&&b.area&&a.area===b.area||a.geocode!=='""'&&b.geocode!=='""'&&a.geocode===b.geocode||a.geometry!=='""'&&b.geometry!=='""'&&a.geometry===b.geometry);}
function alertPresentationContent(row){return[row.headline,row.description,row.instruction].map(alertPresentationText);}
function alertPresentationIdentityConflicts(left,right){for(const field of ['severity','urgency','certainty','category','response','status','messageType','parameters']){const a=left[field],b=right[field];if(a===null||a===undefined||a===''||b===null||b===undefined||b==='')continue;if(JSON.stringify(alertPresentationStable(a))!==JSON.stringify(alertPresentationStable(b)))return true;}return false;}
function samePresentedAlert(left,right){
 const a=alertPresentationRow(left),b=alertPresentationRow(right);
 if(alertPresentationText(a.event)!==alertPresentationText(b.event)||a.validFrom!==b.validFrom||a.validThrough!==b.validThrough)return false;
 const leftId=alertPresentationText(a.productId),rightId=alertPresentationText(b.productId);
 if(leftId&&rightId)return leftId===rightId&&!alertPresentationCoverageConflicts(a,b);
 if(!alertPresentationCoverageMatches(a,b)||alertPresentationIdentityConflicts(a,b))return false;
 const contentA=alertPresentationContent(a),contentB=alertPresentationContent(b);
 return contentA.join('\u0001')===contentB.join('\u0001')&&contentA.some(Boolean);
}
function filterPresentedNwsAlerts(items,presentedAlerts,showFocus=true){
 if(!showFocus||!Array.isArray(presentedAlerts)||!presentedAlerts.length)return items;
 return items.filter(item=>!presentedAlerts.some(alert=>samePresentedAlert(item,alert)));
}
function renderAlerts(){
 const section=document.querySelector('.alertpanel'),list=$('alerts');if(!section||!list)return;
 const result=assessNwsAlertFeed({features:state.alerts},{nowMs:now(),fetchedAtMs:state.lastFetched.alerts,error:state.errors.alerts});
 section.hidden=false;section.classList.remove('alertpanel--minor','alertpanel--moderate','alertpanel--severe','alertpanel--extreme','alertpanel--unknown');
 const openAlerts=new Set(Array.from(list.querySelectorAll?.(".alert-details[open]")||[],node=>node.dataset.alertKey));
 list.replaceChildren();
 if(result.status==='none'){section.hidden=true;return;}
 if(result.status==='unavailable'){
  section.classList.add('alertpanel--unknown');const message=document.createElement('div');message.className='alert-feed-status';message.setAttribute('role','status');message.textContent='NWS alert status unavailable. Check the official NWS feed for current alerts.';list.append(message);return;
 }
 const eventState=typeof normalizedEventState==='function'?normalizedEventState():null;
 const visibleAlerts=filterPresentedNwsAlerts(result.alerts,eventState?.official_alerts,eventState?.show_focus);
 if(!visibleAlerts.length){section.hidden=true;return;}
 const visibleSeverity=visibleAlerts.reduce((highest,item)=>item.rank>highest.rank?item:highest,{rank:0,severity:null}).severity;
 section.classList.add('alertpanel--'+(NWS_SEVERITY_CLASS[visibleSeverity]||'unknown'));
 const overall=document.createElement('div');overall.className='alert-severity';overall.textContent=visibleSeverity?'NWS Severity: '+visibleSeverity:'NWS alert · Severity unavailable';list.append(overall);
 for(const item of visibleAlerts){const p=item.properties,card=document.createElement('article');card.className='alert'+(['Severe','Extreme'].includes(item.severity)?' urgent':'');const heading=document.createElement('strong');heading.textContent=p.event||p.headline||'Weather alert';card.append(heading);const meta=document.createElement('div');meta.className='meta';meta.textContent=[item.severity?(visibleAlerts.length>1?'NWS Severity: '+item.severity:''):'NWS severity unavailable',item.messageExpires?'Message Expires '+dayTime(item.messageExpires)+' ET':''].filter(Boolean).join(' · ');card.append(meta);const ends=item.ends;if(ends){const ending=document.createElement('p');ending.className='alert-summary';ending.textContent='Conditions Expected Through '+dayTime(ends)+' ET';card.append(ending);}if(p.areaDesc||p.description||p.headline||p.instruction){const details=document.createElement('details');details.className='alert-details';if(!details.dataset)details.dataset={};details.dataset.alertKey=String(p.id||item.feature.id||p.event);details.open=openAlerts.has(details.dataset.alertKey);const sum=document.createElement('summary');sum.textContent='Read Official Alert';details.append(sum);const txt=document.createElement('p');txt.style.marginTop='7px';txt.textContent=[p.areaDesc?'Affected Area: '+p.areaDesc:'',p.headline,p.description,p.instruction].filter(Boolean).join('\n\n');details.append(txt);card.append(details);}list.append(card);}
 if(typeof window!=='undefined')window.SacoDisclosures?.init(section);
}
if(typeof module!=='undefined'&&module.exports)module.exports={assessNwsAlertFeed,filterPresentedNwsAlerts,NWS_ALERT_FRESH_MS,NWS_SEVERITY_RANK,NWS_SEVERITY_CLASS};
