import { handlePushApi, pushConfiguration } from './push-http.mjs';
import { readCronStatus, recordCron } from './cron-health.mjs';
import { processCoastalPushEvents } from './coastal-push-events.mjs';
import { evaluatePushThresholds } from './push-threshold-checks.mjs';
import { measurementEligibility } from './notification-contract.mjs';
import { decideAlert } from './threshold-state.mjs';
import { THRESHOLD_SPECS, normalizeThresholdPreferences } from './threshold-preferences.mjs';
import { linkDeviceThresholdSubscriber } from './push-device-store.mjs';
import { syncLinkedThresholdDevices } from './email-device-sync.mjs';
import { dispatchForCron, REFRESH_CRON } from './schedule-dispatch.mjs';
// SacoCast alert Worker. Existing email behavior remains independent of browser push.
// Push stays inert until its explicit runtime flags, VAPID pair, and additive D1 schema are ready.
const NEEDED=["DB","PUBLIC_SITE","ALLOWED_ORIGIN","WORKER_PUBLIC_URL","FROM_EMAIL","SUPPORT_EMAIL","RESEND_API_KEY","TURNSTILE_SITE_KEY","TURNSTILE_SECRET","TOKEN_SECRET"];
const TABLES=["subscribers","push_subscriptions","tokens","alert_state","request_limits"];
const PUSH_TABLES=["coastal_event_snapshots","coastal_event_deliveries","push_devices","push_device_deliveries","push_delivery_queue"];
const THRESHOLD_TABLES=["push_threshold_preferences"];
const encoder=new TextEncoder();
const stamp=()=>Math.floor(Date.now()/1000);
function json(data,status=200){return new Response(JSON.stringify(data),{status,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store","x-content-type-options":"nosniff"}});}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function html(title,content,status=200){return new Response('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>'+escapeHtml(title)+'</title><style>body{margin:3vh auto;padding:18px;max-width:760px;font:16px/1.55 system-ui;background:#081824;color:#e9f7ff}main{padding:25px;border:1px solid #385767;border-radius:16px;background:#132b3c}a{color:#7eead9}input,button{font:inherit;padding:9px;margin:8px 0}input{border-radius:7px;border:1px solid #8095a3}button{min-height:44px}a:focus-visible,input:focus-visible,button:focus-visible{outline:3px solid #8ee6df;outline-offset:3px}.sacocast-brand{display:flex;align-items:center;gap:12px;color:#edf7fc;text-decoration:none;margin:0 0 24px}.sacocast-brand img{width:48px;height:48px;border-radius:12px}.sacocast-brand strong{display:block;font-size:24px}.sacocast-brand small{display:block;font-size:13px;color:#bed0da}h1{font-size:28px;line-height:1.25}button{background:#26ceb7;color:#061b20;border:0;border-radius:7px;cursor:pointer}label{display:block}</style><script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script></head><body><main><a class="sacocast-brand" href="https://nycguy.github.io/saco-coast-watch/"><img src="https://nycguy.github.io/saco-coast-watch/sacocast-app-icon-192.png" alt=""><span><strong>SacoCast</strong><small>Coastal conditions · Clearer decisions</small></span></a><h1>'+escapeHtml(title)+'</h1>'+content+'</main></body></html>',{status,headers:{"content-type":"text/html; charset=utf-8","cache-control":"no-store","referrer-policy":"no-referrer","x-content-type-options":"nosniff","content-security-policy":"default-src 'none'; script-src https://challenges.cloudflare.com; frame-src https://challenges.cloudflare.com; connect-src https://challenges.cloudflare.com; img-src https://nycguy.github.io; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"}});}
function rawToken(){return Array.from(crypto.getRandomValues(new Uint8Array(32)),x=>x.toString(16).padStart(2,"0")).join("");}
async function digest(s){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",encoder.encode(s))),x=>x.toString(16).padStart(2,"0")).join("");}
async function hmac(secret,msg){const k=await crypto.subtle.importKey("raw",encoder.encode(secret),{name:"HMAC",hash:"SHA-256"},false,["sign"]);return Array.from(new Uint8Array(await crypto.subtle.sign("HMAC",k,encoder.encode(msg))),x=>x.toString(16).padStart(2,"0")).join("");}
function configured(e){return NEEDED.every(k=>!!e[k])&&e.TOKEN_SECRET.length>=32;}
async function health(env){
  const missingSettings=NEEDED.filter(k=>!env[k]);
  let databaseConnected=false,missingTables=TABLES,databaseError=null;
  try{if(env.DB){const q=await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table'").all();const found=(q.results||[]).map(x=>x.name);databaseConnected=true;missingTables=TABLES.filter(x=>!found.includes(x));}}
  catch(_){databaseError="Could not query the D1 database";}
  let pushTablesMissing=PUSH_TABLES;
  try{if(env.DB){const q=await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table'").all();const found=(q.results||[]).map(x=>x.name);pushTablesMissing=PUSH_TABLES.filter(x=>!found.includes(x));}}catch(_){/* Keep push disabled if schema inspection fails. */}
  let thresholdTablesMissing=THRESHOLD_TABLES;
  try{if(env.DB){const q=await env.DB.prepare("SELECT name FROM sqlite_master WHERE type='table'").all();const found=(q.results||[]).map(x=>x.name);thresholdTablesMissing=THRESHOLD_TABLES.filter(x=>!found.includes(x));}}catch(_){/* Keep custom threshold push disabled. */}
  const webPushEnabled=env.PUSH_API_ENABLED==="true"&&env.PUSH_EVENTS_ENABLED==="true"&&!!env.VAPID_PUBLIC_KEY&&!!env.VAPID_PRIVATE_KEY&&databaseConnected&&!pushTablesMissing.length;
  const thresholdPushEnabled=webPushEnabled&&!thresholdTablesMissing.length;
  const cron=databaseConnected?await readCronStatus(env.DB):{available:false,channels:{}};
  return json({cron,service:"saco-coastal-alerts",phase:webPushEnabled?"email-and-web-push":"email-release",pilotBuild:thresholdPushEnabled?"web-push-thresholds-v1":webPushEnabled?"web-push-v1":"email-release-v2",configurationReady:configured(env)&&databaseConnected&&!missingTables.length,databaseConnected,missingSettings,missingTables,databaseError,publicSignupEnabled:liveAlerts(env),ownerEmailPilotEnabled:configured(env),emailAlertsEnabled:liveAlerts(env),webPushEnabled,thresholdPushEnabled,pushApiEnabled:env.PUSH_API_ENABLED==="true",pushEventsEnabled:env.PUSH_EVENTS_ENABLED==="true",pushTablesMissing,thresholdTablesMissing,cronRequiresSetup:false});
}
function emailIsOwner(email,env){return typeof email==="string"&&email.trim().toLowerCase()===env.SUPPORT_EMAIL.trim().toLowerCase();}
async function validateTurnstile(req,env,responseToken){
  if(typeof responseToken!=="string"||!responseToken||responseToken.length>2048)return false;
  const resp=await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({secret:env.TURNSTILE_SECRET,response:responseToken,remoteip:req.headers.get("CF-Connecting-IP")||undefined})});
  if(!resp.ok)return false;
  const result=await resp.json();
  return result.success===true&&result.hostname===new URL(req.url).hostname&&result.action==="subscribe";
}
async function sendEmail(env,to,subject,text){
  const response=await fetch("https://api.resend.com/emails",{method:"POST",headers:{"authorization":"Bearer "+env.RESEND_API_KEY,"content-type":"application/json"},body:JSON.stringify({from:env.FROM_EMAIL,to:[to],subject,text,reply_to:env.SUPPORT_EMAIL})});
  if(!response.ok)throw Error("Resend returned "+response.status);
}
function landing(req,env){
  if(!configured(env))return html("Pilot unavailable","<p>Worker configuration is incomplete. Check /health.</p>",503);
  return html("Owner email test",'<p>This private-pilot form only accepts the configured owner support address. It tests an email confirmation; coastal alert delivery remains disabled.</p><form action="/pilot/signup" method="post"><label>Your email <input type="email" name="email" required maxlength="254" autocomplete="email"></label><div class="cf-turnstile" data-sitekey="'+escapeHtml(env.TURNSTILE_SITE_KEY)+'" data-action="subscribe"></div><button type="submit">Send confirmation email</button></form><p><a href="'+escapeHtml(env.PUBLIC_SITE)+'">Back to SacoCast</a></p>');
}
async function requestConfirmation(req,env){
  if(!configured(env))return html("Pilot unavailable","<p>Worker configuration is incomplete.</p>",503);
  // No Origin/Referer header requirement: some valid browser form submissions omit them.
  // Owner-email restriction and server-side Turnstile verification remain mandatory.
  const form=await req.formData(),email=String(form.get("email")||"").trim().toLowerCase();
  if(!emailIsOwner(email,env))return html("Pilot restricted","<p>Only the site owner's support email can enroll in this test.</p>",403);
  const ok=await validateTurnstile(req,env,form.get("cf-turnstile-response"));
  if(!ok)return html("Verification failed","<p>Return to the pilot form and complete the human verification.</p>",403);
  const ip=req.headers.get("CF-Connecting-IP")||"unknown";
  const ipKey=await hmac(env.TOKEN_SECRET,"pilot-email:"+ip);
  const emailKey=await hmac(env.TOKEN_SECRET,"pilot-owner-email:"+email);
  const current=stamp();
  const rows=await env.DB.prepare("SELECT ip_hash,until_ts FROM request_limits WHERE ip_hash IN (?,?)").bind(ipKey,emailKey).all();
  if((rows.results||[]).some(r=>r.until_ts>current))return html("Please wait","<p>A pilot confirmation has already been requested. Please wait 10 minutes before retrying.</p>",429);
  await env.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts").bind(ipKey,current+600).run();
  await env.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts").bind(emailKey,current+600).run();
  const raw=rawToken();
  await env.DB.prepare("INSERT INTO tokens(hash,subscriber_id,email,purpose,payload_json,expires_at) VALUES(?,?,?,?,?,?)").bind(await digest(raw),null,email,"confirm-email","{}",current+3600).run();
  const link=env.WORKER_PUBLIC_URL.replace(/\/$/,"")+"/pilot/confirm?token="+raw;
  try{
    await sendEmail(env,email,"Confirm your SacoCast email pilot","You requested an owner-only email delivery test for SacoCast. Confirm here:\n"+link+"\n\nThis link expires in one hour. Coastal alerts are not yet active.\n\nIf you did not request this, ignore this message. Contact: "+env.SUPPORT_EMAIL);
  }catch(e){console.error("Pilot email send failed",String(e));return html("Email test failed","<p>The email provider did not accept the test message. Check Cloudflare Worker logs; no alerts have been activated.</p>",503);}
  return html("Check your inbox","<p>We sent a one-time confirmation link to the owner support address. No coastal notifications are enabled.</p>");
}
async function confirm(req,env){
  if(!configured(env))return html("Pilot unavailable","<p>Worker configuration is incomplete.</p>",503);
  const url=new URL(req.url);
  const raw=req.method==="GET"?url.searchParams.get("token"):String((await req.formData()).get("token")||"");
  if(!/^[a-f0-9]{64}$/.test(raw||""))return html("Invalid link","<p>Request a new pilot email.</p>",400);
  const tokenHash=await digest(raw);
  const row=await env.DB.prepare("SELECT email,expires_at FROM tokens WHERE hash=? AND purpose='confirm-email' AND used_at IS NULL AND expires_at>?").bind(tokenHash,stamp()).first();
  if(!row||!emailIsOwner(row.email,env))return html("Link unavailable","<p>This link is expired or has already been used.</p>",400);
  if(req.method==="GET")return html("Confirm pilot email",'<p>Confirm the test email for '+escapeHtml(row.email)+'? Coastal alert delivery will remain disabled.</p><form method="post" action="/pilot/confirm"><input type="hidden" name="token" value="'+escapeHtml(raw)+'"><button type="submit">Confirm email</button></form>');
  const ts=stamp();
  const consumed=await env.DB.prepare("UPDATE tokens SET used_at=? WHERE hash=? AND used_at IS NULL AND expires_at>?").bind(ts,tokenHash,ts).run();
  if(consumed.meta?.changes!==1)return html("Link already used","<p>Request a new pilot email if needed.</p>",409);
  const previous=await env.DB.prepare("SELECT id FROM subscribers WHERE email=?").bind(row.email).first();
  if(previous){
    await env.DB.prepare("UPDATE subscribers SET email_confirmed=1,unsubscribed=0,updated_at=? WHERE id=?").bind(ts,previous.id).run();
  }else{
    await env.DB.prepare("INSERT INTO subscribers(id,email,email_confirmed,prefs_json,unsubscribed,created_at,updated_at) VALUES(?,?,?,?,?,?,?)").bind(crypto.randomUUID(),row.email,1,JSON.stringify({metrics:{},channels:{email:true,push:false}}),0,ts,ts).run();
  }
  return html("Email test complete",'<p>Your confirmation worked and your verified email was recorded in D1. <strong>No coastal alerts are being sent yet.</strong></p><p><a href="'+escapeHtml(env.PUBLIC_SITE)+'">Back to SacoCast</a></p>');
}

const DATA_TIMEOUT_MS = 12000;
function dataFetch(url, options={}) {
  return fetch(url, {...options, signal: AbortSignal.timeout(DATA_TIMEOUT_MS)});
}
function utcObservation(ts) {
  if (typeof ts!=="string" || !/^\d{4}-\d\d-\d\d[ T]\d\d:\d\d/.test(ts)) return NaN;
  // NOAA CO-OPS data requests use GMT; NOAA's JSON timestamps have no timezone suffix.
  return Date.parse(ts.replace(" ","T").replace(/(?:Z|\+\d\d:\d\d)?$/,"Z"));
}
function sourceValue(metric,value,timeMs,source,kind="observation",metadata={}) {
  const sourceTimeMs=metadata.sourceTimeMs??Date.now();
  return {metric,value,time:new Date(timeMs).toISOString(),sourceTime:new Date(sourceTimeMs).toISOString(),ageMinutes:Math.round((Date.now()-timeMs)/60000),source,kind,locationId:metadata.locationId||null,sourceRole:metadata.sourceRole||null,sourceId:metadata.sourceId||null,freshness:"current",maturity:metadata.maturity||"unknown",maxAgeMinutes:metadata.maxAgeMinutes??20};
}
async function sourceObservedWater() {
  const p=new URLSearchParams({station:"8418150",product:"water_level",date:"recent",datum:"MLLW",units:"english",time_zone:"gmt",format:"json",application:"saco-coast-watch"});
  const res=await dataFetch("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"+p);
  if(!res.ok)throw Error("NOAA water level HTTP "+res.status);
  const body=await res.json();
  if(body.error)throw Error("NOAA water level response error");
  const rows=Array.isArray(body.data)?body.data:[];
  const points=rows.map(r=>({timeMs:utcObservation(r.t),value:Number(r.v),raw:r})).filter(r=>Number.isFinite(r.timeMs)&&Number.isFinite(r.value)&&r.value>=-20&&r.value<=35).sort((a,b)=>b.timeMs-a.timeMs);
  if(!points.length)throw Error("No valid water observations");
  const latest=points[0];
  if(Math.abs(Date.now()-latest.timeMs)>45*60000)throw Error("Latest water observation is stale");
  return sourceValue("waterObserved",latest.value,latest.timeMs,"NOAA Portland station 8418150; ft MLLW","observation",{locationId:"portland-8418150",sourceRole:"observation",sourceId:"NOAA-COOPS-8418150",maturity:"scientifically_qualified_observation",maxAgeMinutes:45});
}
async function sourceForecastWater() {
  const day=ms=>new Date(ms).toISOString().slice(0,10).replaceAll("-","");
  const p=new URLSearchParams({station:"8418150",product:"ofs_water_level",begin_date:day(Date.now()-86400000),end_date:day(Date.now()+4*86400000),datum:"MLLW",units:"english",time_zone:"gmt",format:"json",application:"saco-coast-watch"});
  const res=await dataFetch("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"+p);
  if(!res.ok)throw Error("NOAA forecast model HTTP "+res.status);
  const body=await res.json();
  if(body.error)throw Error("NOAA forecast model response error");
  const rows=[body.data,body.predictions,body.ofs_water_level,body.forecast].find(Array.isArray)||[];
  const start=Date.now(),end=start+72*3600000;
  const upcoming=rows.map(r=>({timeMs:utcObservation(r.t||r.time),value:Number(r.v??r.value)})).filter(r=>Number.isFinite(r.timeMs)&&r.timeMs>=start&&r.timeMs<=end&&Number.isFinite(r.value)&&r.value>=-20&&r.value<=35).sort((a,b)=>b.value-a.value);
  if(!upcoming.length)throw Error("No usable 72-hour model guidance (not a tide prediction)");
  const peak=upcoming[0];
  return sourceValue("waterForecastPeak72h",peak.value,peak.timeMs,"NOAA Portland station 8418150; ft MLLW","model forecast peak, next 72 hours",{locationId:"portland-8418150",sourceRole:"official_forecast",sourceId:"NOAA-COOPS-8418150-OFS",maturity:"official_operational_forecast",maxAgeMinutes:120});
}
async function sourceBuoy() {
  const res=await dataFetch("https://www.ndbc.noaa.gov/data/realtime2/44007.txt");
  if(!res.ok)throw Error("NDBC buoy HTTP "+res.status);
  const lines=(await res.text()).split(/\r?\n/);
  const head=lines.find(x=>x.startsWith("#")&&x.includes("WSPD")&&x.includes("GST"));
  if(!head)throw Error("Wind column headers unavailable");
  const cols=head.trim().split(/\s+/).map(x=>x.replace(/^#/,""));
  const results=[];
  for(const line of lines){
    if(!line.trim()||line.startsWith("#"))continue;
    const parts=line.trim().split(/\s+/);if(parts.length<cols.length)continue;
    const record=Object.fromEntries(cols.map((c,i)=>[c,parts[i]]));
    let yr=Number(record.YY??record.YYYY);if(yr<100)yr+=2000;
    const timeMs=Date.UTC(yr,Number(record.MM)-1,Number(record.DD),Number(record.hh),Number(record.mm));
    if(!Number.isFinite(timeMs)||Math.abs(Date.now()-timeMs)>90*60000)continue;
    const wspd=Number(record.WSPD),gust=Number(record.GST);
    const mph=ms=>Math.round(ms*2.2369362921*10)/10;
    if(wspd>=0&&wspd<90)results.push(sourceValue("wind",mph(wspd),timeMs,"NOAA/NDBC buoy 44007; mph","observation",{locationId:"offshore-44007",sourceRole:"observation",sourceId:"NOAA-NDBC-44007",maturity:"scientifically_qualified_observation",maxAgeMinutes:90}));
    if(gust>=0&&gust<90)results.push(sourceValue("gust",mph(gust),timeMs,"NOAA/NDBC buoy 44007; mph","observation",{locationId:"offshore-44007",sourceRole:"observation",sourceId:"NOAA-NDBC-44007",maturity:"scientifically_qualified_observation",maxAgeMinutes:90}));
    if(results.length)return results;
  }
  throw Error("No fresh valid buoy wind observations");
}
async function sourceAirTemp() {
  const res=await dataFetch("https://api.weather.gov/stations/KPWM/observations/latest",{headers:{"accept":"application/geo+json","user-agent":"Saco Coast Watch (public coastal conditions; contact: mikewiley.nyc@gmail.com)"}});
  if(!res.ok)throw Error("NWS airport temperature HTTP "+res.status);
  const p=(await res.json()).properties||{};
  const timeMs=Date.parse(p.timestamp),c=p.temperature?.value;
  if(!Number.isFinite(timeMs)||Math.abs(Date.now()-timeMs)>90*60000||typeof c!=="number"||!Number.isFinite(c))throw Error("Latest airport air temperature is missing or stale");
  return sourceValue("airTemp",Math.round((c*9/5+32)*10)/10,timeMs,"NWS Portland Jetport KPWM; °F (not beach temperature)","observation",{locationId:"portland-kpwm",sourceRole:"observation",sourceId:"NWS-KPWM",maturity:"scientifically_qualified_observation",maxAgeMinutes:90});
}

function eligibleMeasurement(reading, now=Date.now()) {
  return measurementEligibility(reading, {
    now,
    maxAgeMinutes: Number.isFinite(reading?.maxAgeMinutes) ? reading.maxAgeMinutes : 20,
  }).eligible;
}
async function pilotData() {
  // Read-only diagnostic; never sends email or activates a coastal alert.
  const providers=[
    ["observedWater",sourceObservedWater],
    ["forecastWater",sourceForecastWater],
    ["buoyWind",sourceBuoy],
    ["airportTemperature",sourceAirTemp],
  ];
  const entries=await Promise.all(providers.map(async ([name,fn])=>{
    try{return [name,{available:true,data:await fn()}];}
    catch(e){console.warn("Pilot weather feed unavailable",name,String(e));return [name,{available:false,error:String(e?.message||e)}];}
  }));
  return json({phase:"read-only-feed-diagnostics",checkedAt:new Date().toISOString(),locationNote:"Portland tide and forecast and offshore buoy/airport conditions are proxies, not property-level flood predictions.",alertsSent:false,sources:Object.fromEntries(entries)});
}

// Read-only threshold demonstration. Values and defaults are illustrative until
// opt-in preferences, durable crossing state, and scheduled delivery are implemented.
async function pilotThresholds() {
  const defaults=[
    {name:"observedWater",label:"Observed Portland water level",threshold:12,unit:"ft MLLW",direction:"at or above",load:sourceObservedWater},
    {name:"forecastWater",label:"Highest Portland model water level over the next 72 hours",threshold:12,unit:"ft MLLW",direction:"at or above",load:sourceForecastWater},
    {name:"wind",label:"Observed offshore sustained wind",threshold:30,unit:"mph",direction:"at or above",load:sourceBuoy},
    {name:"gust",label:"Observed offshore wind gust",threshold:45,unit:"mph",direction:"at or above",load:sourceBuoy},
    {name:"tempHigh",label:"Observed Portland Jetport air temperature",threshold:90,unit:"°F",direction:"at or above",load:sourceAirTemp},
    {name:"tempLow",label:"Observed Portland Jetport air temperature",threshold:32,unit:"°F",direction:"at or below",load:sourceAirTemp}
  ];
  // Fetch each provider only once per dry-run request.
  const [water,forecast,buoy,temp]=await Promise.allSettled([
    sourceObservedWater(),sourceForecastWater(),sourceBuoy(),sourceAirTemp()
  ]);
  const resultFor={
    observedWater:water,forecastWater:forecast,
    wind:buoy,gust:buoy,tempHigh:temp,tempLow:temp
  };
  const tests=defaults.map(spec=>{
    const result=resultFor[spec.name];
    if(result.status!=="fulfilled")
      return {metric:spec.name,label:spec.label,threshold:spec.threshold,unit:spec.unit,status:"source-unavailable",wouldTrigger:null,reason:String(result.reason?.message||result.reason)};
    const raw=Array.isArray(result.value)?result.value.find(x=>x.metric===spec.name):result.value;
    if(!raw||!Number.isFinite(raw.value))
      return {metric:spec.name,label:spec.label,threshold:spec.threshold,unit:spec.unit,status:"source-unavailable",wouldTrigger:null,reason:"Measurement missing"};
    const exceeds=spec.direction==="at or below"?raw.value<=spec.threshold:raw.value>=spec.threshold;
    return {metric:spec.name,label:spec.label,threshold:spec.threshold,unit:spec.unit,direction:spec.direction,value:raw.value,readingTime:raw.time,source:raw.source,status:"evaluated",wouldTrigger:exceeds};
  });
  return json({
    phase:"read-only-threshold-dry-run",checkedAt:new Date().toISOString(),
    note:"Illustrative threshold comparisons only. This does not track threshold crossings, send notifications, or predict flooding at individual Saco properties.",
    alertsSent:false,databaseWrites:false,automatedChecksEnabled:false,tests
  });
}

/**
 * Pure crossing-decision function. It never sends email or writes to D1.
 * The caller must retain per-subscriber/channel/metric state and persist it
 * after successful delivery when real notifications are enabled.
 */
/**
 * Deterministic demonstration of future deduplication behavior; no real
 * measurements, subscriber data, D1 changes, or notification providers.
 */
function pilotEngineCheck() {
  const t=2000000000,threshold=12;
  const step=(prev,value,at,metric="waterObserved")=>decideAlert(prev,value,threshold,metric,at);
  const first=step(null,13,t);
  const repeat=step(first,13,t+300);
  const reset=step(repeat,11,t+600);
  const cooldown=step(reset,13,t+900);
  const resetAgain=step(cooldown,11,t+1200);
  const second=step(resetAgain,13,t+4500);
  const tempLow=decideAlert(null,31,32,"tempLow",t);
  const tempHigh=decideAlert(null,55,90,"tempHigh",t);
  const cases=[
    {name:"initial crossing sends once",pass:first.send===true,decision:first},
    {name:"remaining above does not resend",pass:repeat.send===false&&repeat.reason==="already-active",decision:repeat},
    {name:"falling below resets the crossing",pass:reset.active===0&&!reset.send,decision:reset},
    {name:"recrossing during cooldown does not resend",pass:cooldown.send===false&&cooldown.reason==="one-hour-cooldown",decision:cooldown},
    {name:"new crossing after cooldown can send",pass:second.send===true&&second.reason==="new-crossing",decision:second},
    {name:"low temperature checks the correct direction",pass:tempLow.send===true&&tempHigh.send===false,decision:tempLow},
  ];
  return json({
    phase:"in-memory-alert-engine-check",
    build:"email-test-v5",
    passed:cases.every(c=>c.pass),testCount:cases.length,
    simulationsOnly:true,realAlertsSent:false,databaseWrites:false,
    message:"This checks crossing/cooldown logic only. Real alert delivery, scheduled checking, preferences and unsubscribe are not enabled.",
    cases
  },cases.every(c=>c.pass)?200:500);
}

// Manually triggered, owner-only simulated message to verify end-to-end email sending.
// This is not an automatic alert and does not modify subscription or alert history.
function testAlertForm(env) {
  if(!configured(env))return html("Email test unavailable","<p>Worker configuration is incomplete.</p>",503);
  return html("Send a simulated alert email",
    '<p><strong>TEST ONLY.</strong> This sends one clearly labeled example email to the verified site owner. It uses invented water-level data and does not activate storm alerts.</p>'+
    '<form method="post" action="/pilot/test-alert-email">'+
    '<div class="cf-turnstile" data-sitekey="'+escapeHtml(env.TURNSTILE_SITE_KEY)+'" data-action="subscribe"></div>'+
    '<button type="submit">Send TEST email</button></form>'+
    '<p><a href="'+escapeHtml(env.PUBLIC_SITE)+'">Return to SacoCast</a></p>');
}
async function sendSimulatedOwnerAlert(req,env) {
  if(!configured(env))return html("Email test unavailable","<p>Worker configuration is incomplete.</p>",503);
  const owner=env.SUPPORT_EMAIL.trim().toLowerCase();
  const verified=await env.DB.prepare("SELECT id FROM subscribers WHERE email=? AND email_confirmed=1 AND unsubscribed=0").bind(owner).first();
  if(!verified)return html("Email not verified","<p>Finish the owner email confirmation test before sending a simulated alert.</p>",403);
  const form=await req.formData();
  if(!await validateTurnstile(req,env,form.get("cf-turnstile-response")))
    return html("Verification failed","<p>Go back and complete the Turnstile check before trying again.</p>",403);
  const current=stamp(),ip=req.headers.get("CF-Connecting-IP")||"unknown";
  const ipKey=await hmac(env.TOKEN_SECRET,"simulated-alert:ip:"+ip);
  const emailKey=await hmac(env.TOKEN_SECRET,"simulated-alert:owner:"+owner);
  const limits=await env.DB.prepare("SELECT ip_hash,until_ts FROM request_limits WHERE ip_hash IN (?,?)").bind(ipKey,emailKey).all();
  if((limits.results||[]).some(row=>row.until_ts>current))
    return html("Please wait","<p>A test email was requested recently. Try again in 10 minutes; no automated alert was enabled.</p>",429);
  // Reserve the cooldown before calling Resend, limiting repeated sends on rapid retries.
  await env.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts").bind(ipKey,current+600).run();
  await env.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts").bind(emailKey,current+600).run();
  const subject="[TEST ONLY] SacoCast simulated water-level threshold alert";
  const message=[
    "TEST ONLY — SIMULATED READING — NOT A REAL WEATHER OR FLOOD ALERT",
    "",
    "This is a one-time, owner-requested test of the email delivery system.",
    "SIMULATED observed Portland water level: 13.0 ft MLLW.",
    "SIMULATED threshold: 12.0 ft MLLW.",
    "Simulated result: a new upward crossing would qualify for an email.",
    "",
    "The 13.0 ft figure is invented for testing. It is not a live NOAA reading.",
    "No coastal warning or public signup has been activated. No ongoing notifications will be sent.",
    "This message is not a flood prediction for Saco properties. Follow official NWS warnings for safety decisions.",
    "",
    "Questions: "+env.SUPPORT_EMAIL
  ].join("\n");
  try{
    await sendEmail(env,owner,subject,message);
  }catch(e){
    console.error("Owner simulated alert delivery failed",String(e));
    return html("Test email failed","<p>Resend did not accept this simulated message. Check the Worker logs and try again after the cooldown. No actual coastal alerts are active.</p>",503);
  }
  return html("Test email submitted","<p>Resend accepted the clearly labeled <strong>TEST ONLY</strong> message for delivery to the verified owner address. Check your inbox. Actual coastal alerts, public signup, and Web Push remain disabled.</p>");
}

// Public email release is gated; pilot-verified email alone does NOT imply alert consent.
const ALERTS=THRESHOLD_SPECS.map(spec=>[spec.id,spec.label,spec.unit,spec.defaultThreshold,spec.min,spec.max]);
const liveAlerts=e=>configured(e)&&e.LIVE_ALERTS==="true";
const siteUrl=e=>e.WORKER_PUBLIC_URL.replace(/\/$/,"");
function publicPage(e,title,body,status=200){return html(title,body+'<p><a href="'+escapeHtml(e.PUBLIC_SITE)+'">Back to SacoCast</a></p><p>Support: '+escapeHtml(e.SUPPORT_EMAIL)+'</p>',status);}
function alertFields(values={}) {
 return '<fieldset class="threshold-group"><legend>Custom Threshold Alerts</legend><p>Choose the conditions you care about. Email alerts are sent when selected thresholds are crossed.</p>'+
 ALERTS.map(([id,label,unit,def,low,high])=>{
  const p=values[id]||{enabled:id==="waterObserved"||id==="waterForecast",threshold:def};
  const direction=id==="tempLow"?"At or below":"At or above";
  return '<label class="threshold-row"><span class="threshold-name"><input type="checkbox" name="'+id+'_enabled" '+(p.enabled?'checked':'')+'> '+escapeHtml(label)+'</span><span class="threshold-value">'+direction+' <input type="number" inputmode="decimal" name="'+id+'_threshold" min="'+low+'" max="'+high+'" step="0.1" value="'+escapeHtml(p.threshold)+'"> '+escapeHtml(unit)+'</span></label>';
 }).join("")+'</fieldset>';
}
function alertForm(e){
 if(!liveAlerts(e))return publicPage(e,"Alerts not yet open","<p>The email notification service is being prepared.</p>",503);
 return publicPage(e,"Create Email Alerts",
 '<style>.threshold-group{border:1px solid #426273;border-radius:12px;padding:16px;margin:20px 0}.threshold-group legend{font-weight:700;font-size:1.15rem;padding:0 8px}.threshold-row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;border-top:1px solid #355266;padding:15px 0;margin:0}.threshold-name{display:flex;align-items:center;gap:8px;flex:1 1 225px}.threshold-name input{width:20px;height:20px;flex-shrink:0}.threshold-value{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.threshold-value input{width:76px;max-width:25vw;border-radius:7px;border:1px solid #758b99}.email-field input{display:block;box-sizing:border-box;width:100%;max-width:440px;border:1px solid #758b99;border-radius:8px}.email-submit{min-height:48px;padding:12px 18px}.delivery-note{border-left:3px solid #26ceb7;padding-left:12px}@media(max-width:480px){main{padding:16px}.threshold-row{align-items:flex-start}.threshold-value{padding-left:28px}.threshold-group{padding:12px}}</style>'+
 '<p>Use the same custom threshold choices as SacoCast app notifications. Email delivery requires address verification. Notifications may be delayed or unavailable and are not official NWS warnings or property-level flood predictions.</p>'+
 '<form action="/alerts/subscribe" method="post"><label class="email-field">Email address <input type="email" name="email" maxlength="254" autocomplete="email" inputmode="email" required></label>'+alertFields()+
 '<p class="delivery-note"><strong>Delivery method:</strong> Email. To receive app notifications as well, open SacoCast on a supported device and enable them there.</p>'+
 '<label><input type="checkbox" name="consent" required> I request emails about my selected thresholds and agree to the <a href="/alerts/terms">terms</a> and <a href="/alerts/privacy">privacy information</a>.</label>'+
 '<div class="cf-turnstile" data-sitekey="'+escapeHtml(e.TURNSTILE_SITE_KEY)+'" data-action="subscribe"></div>'+
 '<button class="email-submit" type="submit">Send Verification Email</button></form><p><a href="/alerts/manage">Manage Existing Email Alerts</a></p>');
}
function validAddress(s){return typeof s==="string"&&s.length<255&&/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);}
function thresholds(form){
 let selected=0,metrics={};
 for(const [id,label,unit,def,low,high] of ALERTS){
   const raw=String(form.get(id+"_threshold")??def).trim(),threshold=Number(raw);
   if(!raw||!Number.isFinite(threshold)||threshold<low||threshold>high)throw Error("Invalid "+label+" threshold");
   const enabled=form.get(id+"_enabled")==="on";
   metrics[id]={enabled,threshold};if(enabled)selected++;
 }
 if(!selected)throw Error("Choose at least one threshold.");
 return metrics;
}
async function rateCheck(e,tag){
 const h=await hmac(e.TOKEN_SECRET,"alert-rate:"+tag),t=stamp();
 const result=await e.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts WHERE request_limits.until_ts<?").bind(h,t+600,t).run();
 return result.meta?.changes===1;
}
async function issueToken(e,email,purpose,payload,ttl=3600,id=null){
 const raw=rawToken();
 await e.DB.prepare("INSERT INTO tokens(hash,subscriber_id,email,purpose,payload_json,expires_at) VALUES(?,?,?,?,?,?)").bind(await digest(raw),id,email,purpose,JSON.stringify(payload),stamp()+ttl).run();
 return raw;
}
async function lookToken(e,raw,purpose){
 if(typeof raw!=="string"||!/^[a-f0-9]{64}$/.test(raw))return null;
 return e.DB.prepare("SELECT * FROM tokens WHERE hash=? AND purpose=? AND used_at IS NULL AND expires_at>?").bind(await digest(raw),purpose,stamp()).first();
}
async function takePublicToken(e,raw){
 const t=stamp(),result=await e.DB.prepare("UPDATE tokens SET used_at=? WHERE hash=? AND used_at IS NULL AND expires_at>?").bind(t,await digest(raw),t).run();
 return result.meta?.changes===1;
}
async function subscribeEmail(req,e){
 if(!liveAlerts(e))return publicPage(e,"Unavailable","<p>Signups are not open.</p>",503);
 let form,metrics;
 try{form=await req.formData();metrics=thresholds(form);}catch(err){return publicPage(e,"Invalid thresholds","<p>"+escapeHtml(err.message)+"</p>",400);}
 const email=String(form.get("email")||"").trim().toLowerCase();
 if(!validAddress(email)||form.get("consent")!=="on")return publicPage(e,"Invalid request","<p>Provide a valid email and consent to alerts.</p>",400);
 if(!await validateTurnstile(req,e,form.get("cf-turnstile-response")))return publicPage(e,"Verification failed","<p>Please retry Turnstile.</p>",403);
 const ip=req.headers.get("CF-Connecting-IP")||"unknown";
 if(!await rateCheck(e,"signup-ip:"+ip)||!await rateCheck(e,"signup-email:"+email))return publicPage(e,"Please wait","<p>Try again in ten minutes.</p>",429);
 const raw=await issueToken(e,email,"alerts-confirm",{metrics,requestedAt:stamp(),termsVersion:"2026-09"});
 try{await sendEmail(e,email,"Confirm your SacoCast coastal email alerts",
  "Confirm your requested custom threshold emails:\n"+siteUrl(e)+"/alerts/confirm?token="+raw+
  "\n\nExpires in 1 hour. No alerts are sent until you confirm. This is not an official weather-warning service. Contact "+e.SUPPORT_EMAIL);}
 catch(err){console.error("Confirmation send failed",String(err));return publicPage(e,"Email unavailable","<p>Try again later.</p>",503);}
 return publicPage(e,"Check your inbox","<p>Follow the verification link to activate your chosen alerts.</p>");
}
function replacementChoice(raw,action,existing){
 const token='<input type="hidden" name="token" value="'+escapeHtml(raw)+'">';
 if(!existing)return '<form method="post" action="'+action+'">'+token+'<button type="submit">Confirm and activate</button></form>';
 return '<p><strong>Existing email alerts found.</strong> Your current alerts will remain unchanged unless you explicitly replace them.</p><form method="post" action="'+action+'">'+token+'<button type="submit" name="choice" value="replace">Replace Existing Alerts</button> <button type="submit" name="choice" value="keep">Keep Existing Alerts</button></form><p>Choose Keep to leave your current alerts unchanged. You can manage them using an email verification link.</p>';
}
async function confirmEmail(req,e){
 if(!liveAlerts(e))return publicPage(e,"Unavailable","<p>Contact support.</p>",503);
 const form=req.method==="POST"?await req.formData():null;
 const raw=req.method==="GET"?new URL(req.url).searchParams.get("token"):String(form.get("token")||"");
 const row=await lookToken(e,raw,"alerts-confirm");
 if(!row)return publicPage(e,"Invalid confirmation link","<p>Request a new signup link.</p>",400);
 const existing=await e.DB.prepare("SELECT id FROM subscribers WHERE email=? AND email_confirmed=1 AND unsubscribed=0").bind(row.email).first();
 if(req.method==="GET")return publicPage(e,"Confirm coastal email alerts",replacementChoice(raw,"/alerts/confirm",!!existing));
 if(existing&&form.get("choice")==="keep")return publicPage(e,"Existing alerts kept","<p>Your current alerts have not been changed.</p>");
 if(existing&&form.get("choice")!=="replace")return publicPage(e,"Choose an option","<p>Explicit confirmation is required to replace existing alerts.</p>",400);
 let payload;try{payload=JSON.parse(row.payload_json);if(!payload.metrics||!payload.requestedAt)throw Error("Invalid");}catch(_){return publicPage(e,"Invalid link","<p>Request another.</p>",400);}
 if(!await takePublicToken(e,raw))return publicPage(e,"Link already used","<p>Request another.</p>",409);
 const now=stamp(),prefs=JSON.stringify({metrics:payload.metrics,channels:{email:true,push:false},emailOptInAt:now,termsVersion:payload.termsVersion});
 const prior=await e.DB.prepare("SELECT id FROM subscribers WHERE email=?").bind(row.email).first();
 let subscriberId;
 if(prior){
  subscriberId=prior.id;
  await e.DB.prepare("UPDATE subscribers SET email_confirmed=1,unsubscribed=0,prefs_json=?,updated_at=? WHERE id=?").bind(prefs,now,subscriberId).run();
  await e.DB.prepare("DELETE FROM alert_state WHERE subscriber_id=? AND channel='email'").bind(subscriberId).run();
 }else{
  subscriberId=crypto.randomUUID();
  await e.DB.prepare("INSERT INTO subscribers(id,email,email_confirmed,prefs_json,unsubscribed,created_at,updated_at) VALUES(?,?,?,?,?,?,?)").bind(subscriberId,row.email,1,prefs,0,now,now).run();
 }
 await syncLinkedThresholdDevices(e.DB,subscriberId,payload.metrics,true,now);
 return publicPage(e,"Email alerts activated","<p>Your selected thresholds are active for scheduled checks. Delivery is best effort, not an emergency warning system.</p>");
}
async function confirmPushThresholdEmail(req,e){
  if(!liveAlerts(e))return publicPage(e,"Unavailable","<p>Contact support.</p>",503);
  const form=req.method==="POST"?await req.formData():null;
  const raw=req.method==="GET"?new URL(req.url).searchParams.get("token"):String(form.get("token")||"");
  const row=await lookToken(e,raw,"push-threshold-email-confirm");
  if(!row)return publicPage(e,"Invalid confirmation link","<p>Request a new email confirmation from SacoCast.</p>",400);
  let payload;try{payload=JSON.parse(row.payload_json);if(!payload.deviceId)throw Error("Invalid");}catch(_){return publicPage(e,"Invalid link","<p>Request another confirmation from SacoCast.</p>",400);}
  const existing=await e.DB.prepare("SELECT id FROM subscribers WHERE email=? AND email_confirmed=1 AND unsubscribed=0").bind(row.email).first();
  if(req.method==="GET")return publicPage(e,"Confirm custom alert email delivery",replacementChoice(raw,"/alerts/push-confirm",!!existing));
  if(existing&&form.get("choice")==="keep")return publicPage(e,"Existing alerts kept","<p>Your current email alerts have not been changed.</p>");
  if(existing&&form.get("choice")!=="replace")return publicPage(e,"Choose an option","<p>Explicit confirmation is required to replace existing email alerts.</p>",400);
  const device=await e.DB.prepare("SELECT p.prefs_json FROM push_devices d JOIN push_threshold_preferences p ON p.device_id=d.id WHERE d.id=? AND d.enabled=1").bind(payload.deviceId).first();
  let thresholdPrefs;
  try{thresholdPrefs=normalizeThresholdPreferences(JSON.parse(device?.prefs_json||""));}catch(_){thresholdPrefs=null;}
  if(!thresholdPrefs||thresholdPrefs.channels.email!==true)return publicPage(e,"Email delivery no longer requested","<p>Email delivery is currently off on this device. Re-enable it in SacoCast if you want to link an address.</p>",409);
  if(!await takePublicToken(e,raw))return publicPage(e,"Link already used","<p>Request another confirmation from SacoCast.</p>",409);
  const now=stamp();
  const prior=await e.DB.prepare("SELECT id,prefs_json FROM subscribers WHERE email=?").bind(row.email).first();
  let subscriberId;
  const emailPrefs={metrics:thresholdPrefs.metrics,channels:{email:true,push:thresholdPrefs.channels.push},emailOptInAt:now,termsVersion:"2026-10"};
  if(prior){
    subscriberId=prior.id;
    await e.DB.prepare("UPDATE subscribers SET email_confirmed=1,unsubscribed=0,prefs_json=?,updated_at=? WHERE id=?").bind(JSON.stringify(emailPrefs),now,subscriberId).run();
  }else{
    subscriberId=crypto.randomUUID();
    await e.DB.prepare("INSERT INTO subscribers(id,email,email_confirmed,prefs_json,unsubscribed,created_at,updated_at) VALUES(?,?,?,?,?,?,?)").bind(subscriberId,row.email,1,JSON.stringify(emailPrefs),0,now,now).run();
  }
  if(!await linkDeviceThresholdSubscriber(e.DB,payload.deviceId,subscriberId,thresholdPrefs,now))return publicPage(e,"Device unavailable","<p>The app notification device is no longer enrolled. Reopen SacoCast and save your settings again.</p>",409);
  await e.DB.prepare("DELETE FROM alert_state WHERE subscriber_id=? AND channel='email'").bind(subscriberId).run();
  await e.DB.prepare("DELETE FROM alert_state WHERE subscriber_id=? AND channel='push'").bind(payload.deviceId).run();
  return publicPage(e,"Email delivery activated","<p>Your selected custom thresholds can now be delivered by app notification, email, or both according to the choices saved on this device.</p>");
}

async function unsubscribeLink(e,s){
 const sig=await hmac(e.TOKEN_SECRET,"unsub:"+s.id+":"+s.email);
 return siteUrl(e)+"/alerts/unsubscribe?token="+s.id+"."+sig;
}
async function unsubscribeEmail(req,e){
 if(!configured(e))return html("Unavailable","<p>Contact the site owner to stop alerts.</p>",503);
 const raw=req.method==="GET"?new URL(req.url).searchParams.get("token"):String((await req.formData()).get("token")||"");
 const m=/^([a-f0-9-]{36})\.([a-f0-9]{64})$/.exec(raw||"");
 if(!m)return publicPage(e,"Invalid link","<p>Contact support to unsubscribe.</p>",400);
 const s=await e.DB.prepare("SELECT * FROM subscribers WHERE id=?").bind(m[1]).first();
 if(!s||await hmac(e.TOKEN_SECRET,"unsub:"+s.id+":"+s.email)!==m[2])return publicPage(e,"Invalid link","<p>Contact support to unsubscribe.</p>",400);
 if(req.method==="GET")return publicPage(e,"Stop coastal alerts",
  '<p>Stop all alert emails to '+escapeHtml(s.email)+'?</p><form method="post" action="/alerts/unsubscribe"><input type="hidden" name="token" value="'+escapeHtml(raw)+'"><button type="submit">Stop alerts</button></form>');
 const now=stamp();
 await e.DB.prepare("UPDATE subscribers SET unsubscribed=1,email_confirmed=0,updated_at=? WHERE id=?").bind(now,s.id).run();
 let subscriberPrefs;try{subscriberPrefs=JSON.parse(s.prefs_json||"{}");}catch(_){subscriberPrefs={};}
 await syncLinkedThresholdDevices(e.DB,s.id,subscriberPrefs.metrics,false,now);
 await e.DB.prepare("DELETE FROM alert_state WHERE subscriber_id=?").bind(s.id).run();
 await e.DB.prepare("DELETE FROM push_subscriptions WHERE subscriber_id=?").bind(s.id).run();
 return publicPage(e,"Unsubscribed","<p>Alerts to this address have been stopped.</p>");
}
function alertLegal(e,privacy){
 return publicPage(e,privacy?"Privacy information":"Terms of email alerts",privacy?
 "<p>We store email, selected thresholds, confirmation and alert state in Cloudflare D1. Short-lived hashed IP addresses reduce abuse. Resend sends email messages. Unsubscribing stops emails but does not immediately delete records; contact support to request deletion. We do not collect phone numbers or sell subscription information.</p>":
 "<p>Emails are optional, best-effort custom threshold notices based on the Portland gauge, forecast model, offshore buoy and airport. These are not property-specific flooding forecasts or official emergency warnings. Consult the National Weather Service and local authorities for safety decisions. You may unsubscribe using links in messages.</p>");
}

function managementForm(e){
 if(!liveAlerts(e))return publicPage(e,"Alert management paused","<p>Contact support for assistance.</p>",503);
 return publicPage(e,"Manage Email Alerts",
  '<p>We will send a one-time management link to the address on your subscription.</p><form method="post" action="/alerts/manage/request">'+
  '<label>Email <input type="email" name="email" required maxlength="254"></label>'+
  '<div class="cf-turnstile" data-sitekey="'+escapeHtml(e.TURNSTILE_SITE_KEY)+'" data-action="subscribe"></div>'+
  '<button type="submit">Send Management Link</button></form>');
}
async function managementRequest(req,e){
 if(!liveAlerts(e))return publicPage(e,"Management paused","<p>Contact support.</p>",503);
 const fd=await req.formData(),email=String(fd.get("email")||"").trim().toLowerCase();
 if(!validAddress(email)||!await validateTurnstile(req,e,fd.get("cf-turnstile-response")))
  return publicPage(e,"Invalid request","<p>Enter a valid email and complete human verification.</p>",400);
 if(!await rateCheck(e,"manage-email:"+email))
  return publicPage(e,"Please wait","<p>Request another link in ten minutes.</p>",429);
 const sub=await e.DB.prepare("SELECT id,email FROM subscribers WHERE email=? AND email_confirmed=1 AND unsubscribed=0").bind(email).first();
 if(sub){
  const raw=await issueToken(e,email,"alerts-manage",{},1800,sub.id);
  try{await sendEmail(e,email,"Manage your SacoCast email alerts",
   "One-time management link (expires in 30 minutes):\n"+siteUrl(e)+"/alerts/manage/edit?token="+raw+
   "\n\nIgnore this if you did not request it. Support: "+e.SUPPORT_EMAIL);}
  catch(err){console.error("Management link send failed",String(err));return publicPage(e,"Email unavailable","<p>Please try again later.</p>",503);}
 }
 return publicPage(e,"Check your inbox","<p>If the address has an active subscription, a management link was sent.</p>");
}
async function managementEdit(req,e){
 if(!liveAlerts(e))return publicPage(e,"Management paused","<p>Contact support.</p>",503);
 const raw=req.method==="GET"?new URL(req.url).searchParams.get("token"):String((await req.formData()).get("token")||"");
 const t=await lookToken(e,raw,"alerts-manage");
 if(!t)return publicPage(e,"Link expired","<p>Request another management link.</p>",400);
 const sub=await e.DB.prepare("SELECT * FROM subscribers WHERE id=? AND email_confirmed=1 AND unsubscribed=0").bind(t.subscriber_id).first();
 if(!sub)return publicPage(e,"Subscription not found","<p>Contact support.</p>",404);
 let pref;try{pref=JSON.parse(sub.prefs_json);}catch(_){return publicPage(e,"Preferences unavailable","<p>Contact support.</p>",503);}
 if(req.method==="GET"){
  return publicPage(e,"Update your thresholds",
   '<p>Subscribed email: '+escapeHtml(sub.email)+'</p><form method="post" action="/alerts/manage/edit">'+
   '<input type="hidden" name="token" value="'+escapeHtml(raw)+'">'+
   alertFields(pref.metrics)+'<button type="submit">Save thresholds</button></form>'+
   '<p><a href="'+escapeHtml(await unsubscribeLink(e,sub))+'">Stop all alerts</a></p>');
 }
 const fd=await req.formData();let next;
 try{next=thresholds(fd);}catch(err){return publicPage(e,"Invalid thresholds","<p>"+escapeHtml(err.message)+"</p>",400);}
 if(!await takePublicToken(e,raw))return publicPage(e,"Link already used","<p>Request another management link.</p>",409);
 await e.DB.prepare("UPDATE subscribers SET prefs_json=?,updated_at=? WHERE id=?")
  .bind(JSON.stringify({...pref,metrics:next,channels:{email:true,push:false}}),stamp(),sub.id).run();
 await syncLinkedThresholdDevices(e.DB,sub.id,next,true,stamp());
 await e.DB.prepare("DELETE FROM alert_state WHERE subscriber_id=? AND channel='email'").bind(sub.id).run();
 return publicPage(e,"Thresholds saved","<p>Your new preferences are active. This management link can no longer be used.</p>");
}
function createThresholdMeasurementLoader(){
 let promise;
 return ()=>promise||(promise=(async()=>{
  const [water,forecast,buoy,temp]=await Promise.allSettled([sourceObservedWater(),sourceForecastWater(),sourceBuoy(),sourceAirTemp()]);
  for(const [metric,result] of Object.entries({water,forecast,buoy,temp}))
   if(result.status==="rejected")console.warn("Source unavailable for alerts",metric,String(result.reason));
  return {
   waterObserved:water.status==="fulfilled"?water.value:null,
   waterForecast:forecast.status==="fulfilled"?forecast.value:null,
   wind:buoy.status==="fulfilled"?buoy.value.find(x=>x.metric==="wind"):null,
   gust:buoy.status==="fulfilled"?buoy.value.find(x=>x.metric==="gust"):null,
   tempHigh:temp.status==="fulfilled"?temp.value:null,
   tempLow:temp.status==="fulfilled"?temp.value:null
  };
 })());
}
async function liveEmailChecks(e){return runLiveEmailChecks(e,createThresholdMeasurementLoader());}
async function runLiveEmailChecks(e,loadMeasurements){
 if(!liveAlerts(e))return;
 const t=stamp(),leaseKey=await hmac(e.TOKEN_SECRET,"scheduled-email-lease");
 const lease=await e.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts WHERE request_limits.until_ts<?").bind(leaseKey,t+240,t).run();
 if(lease.meta?.changes!==1)return;
 let sent=0,errors=0;
 try{
  const measurements=await loadMeasurements();
  const startUtc=Math.floor(t/86400)*86400;
  const quota=await e.DB.prepare("SELECT COUNT(*) AS total FROM tokens WHERE purpose='alerts-delivery-quota' AND used_at>=?").bind(startUtc).first();
  let daily=Number(quota?.total||0);
  // Bounded daily alert volume helps stay inside a free email allowance; confirmation
  // and management emails also count toward provider limits and cannot be guaranteed.
  const pageSize=75,maxScanned=1000;
  let scanned=0,offset=0;
  while(sent<8&&daily<60&&scanned<maxScanned){
   const batch=await e.DB.prepare("SELECT * FROM subscribers WHERE email_confirmed=1 AND unsubscribed=0 ORDER BY id LIMIT ? OFFSET ?").bind(pageSize,offset).all();
   const subs=batch.results||[];
   if(!subs.length)break;
   scanned+=subs.length;offset+=subs.length;
   for(const sub of subs){
    if(sent>=8||daily>=60)break;
    let preferences;
    try{preferences=JSON.parse(sub.prefs_json);}catch(_){continue;}
    // Owner email pilot verified an address, but never opted in to real alerts.
    if(!preferences.emailOptInAt||preferences.channels?.email!==true)continue;
    for(const [metric,label,unit] of ALERTS){
     if(sent>=8||daily>=60)break;
     const requested=preferences.metrics?.[metric],m=measurements[metric];
     if(!requested?.enabled||!m||!Number.isFinite(m.value)||!eligibleMeasurement(m, t*1000))continue;
     const old=await e.DB.prepare("SELECT active,last_sent FROM alert_state WHERE subscriber_id=? AND channel='email' AND metric=?").bind(sub.id,metric).first();
     const previous=old?{active:old.active,lastSent:old.last_sent}:null;
     const decision=decideAlert(previous,m.value,requested.threshold,metric,stamp());
     if(!decision.send){
      if(!old||old.active!==decision.active){
       await e.DB.prepare("INSERT INTO alert_state(subscriber_id,channel,metric,active,last_sent) VALUES(?,'email',?,?,?) ON CONFLICT(subscriber_id,channel,metric) DO UPDATE SET active=excluded.active,last_sent=excluded.last_sent").bind(sub.id,metric,decision.active,decision.lastSent).run();
      }
      continue;
     }
     const body=[
      "Your SacoCast custom threshold was reached.",
      "",
      "Condition: "+label,
      "Reading/model value: "+m.value+" "+unit,
      "Your selected threshold: "+requested.threshold+" "+unit,
      "Reading or model peak time (UTC): "+m.time,
      "Source: "+m.source,
      metric==="waterForecast"?"This is MODEL GUIDANCE, not an observation.":"This is a recent observation.",
      "",
      "This is NOT an official NWS warning or a forecast of flood depth at your property. Follow NWS and local emergency guidance for safety decisions.",
      "",
      "Manage preferences: "+siteUrl(e)+"/alerts/manage",
      "Stop all alert emails: "+await unsubscribeLink(e,sub),
      "Support: "+e.SUPPORT_EMAIL
     ].join("\n");
     // Reserve quota first so an unexpected retry will not bypass daily limits.
     await e.DB.prepare("INSERT INTO tokens(hash,subscriber_id,email,purpose,payload_json,expires_at,used_at) VALUES(?,?,?,?,?,?,?)").bind(
       await digest(rawToken()),sub.id,null,"alerts-delivery-quota",JSON.stringify({metric}),t+2*86400,stamp()).run();
     daily++;
     try{
      await sendEmail(e,sub.email,"SacoCast threshold reached: "+label,body);
      sent++;
      await e.DB.prepare("INSERT INTO alert_state(subscriber_id,channel,metric,active,last_sent) VALUES(?,'email',?,1,?) ON CONFLICT(subscriber_id,channel,metric) DO UPDATE SET active=1,last_sent=excluded.last_sent").bind(sub.id,metric,stamp()).run();
     }catch(err){errors++;console.error("Email delivery failed for",metric,String(err));}
    }
   }
   if(subs.length<pageSize)break;
  }
  await e.DB.prepare("DELETE FROM tokens WHERE expires_at<?").bind(stamp()-86400).run();
  await e.DB.prepare("DELETE FROM request_limits WHERE until_ts<?").bind(stamp()-86400).run();
  console.log("Coastal email check",JSON.stringify({sent,errors,scanned,daily}));
 }finally{
  await e.DB.prepare("UPDATE request_limits SET until_ts=? WHERE ip_hash=? AND until_ts=?").bind(stamp()-1,leaseKey,t+240).run();
 }
}
async function livePushThresholdChecks(e,loadMeasurements){
 if(e.PUSH_API_ENABLED!=="true"||e.PUSH_EVENTS_ENABLED!=="true"||!e.VAPID_PUBLIC_KEY||!e.VAPID_PRIVATE_KEY||!e.DB||!e.TOKEN_SECRET)return;
 const t=stamp(),leaseKey=await hmac(e.TOKEN_SECRET,"scheduled-push-threshold-lease");
 const lease=await e.DB.prepare("INSERT INTO request_limits(ip_hash,until_ts) VALUES(?,?) ON CONFLICT(ip_hash) DO UPDATE SET until_ts=excluded.until_ts WHERE request_limits.until_ts<?").bind(leaseKey,t+240,t).run();
 if(lease.meta?.changes!==1)return;
 try{
  const optedIn=await e.DB.prepare("SELECT 1 AS opted_in FROM push_devices d JOIN push_threshold_preferences p ON p.device_id=d.id WHERE d.enabled=1 AND json_valid(p.prefs_json)=1 AND json_extract(p.prefs_json,'$.channels.push')=1 AND (json_extract(p.prefs_json,'$.metrics.waterObserved.enabled')=1 OR json_extract(p.prefs_json,'$.metrics.waterForecast.enabled')=1 OR json_extract(p.prefs_json,'$.metrics.wind.enabled')=1 OR json_extract(p.prefs_json,'$.metrics.gust.enabled')=1 OR json_extract(p.prefs_json,'$.metrics.tempHigh.enabled')=1 OR json_extract(p.prefs_json,'$.metrics.tempLow.enabled')=1) LIMIT 1").first();
  if(!optedIn)return {devicesScanned:0,attempted:0,sent:0,expired:0,failed:0};
  const result=await evaluatePushThresholds(e,await loadMeasurements(),t);
  if(result.sent||result.expired||result.failed)console.log("App threshold push check",JSON.stringify(result));
  return result;
 }finally{
  await e.DB.prepare("UPDATE request_limits SET until_ts=? WHERE ip_hash=? AND until_ts=?").bind(stamp()-1,leaseKey,t+240).run();
 }
}
export default{
  async fetch(req,env){
    const path=new URL(req.url).pathname;
    try{
      if(path.startsWith('/push/')) {
        const allowed = req.headers.get('Origin') === env.ALLOWED_ORIGIN;
        if (req.method === 'OPTIONS') {
          if (!allowed) return json({ error: 'Origin not allowed' }, 403);
          return new Response(null, { status: 204, headers: { 'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN, 'Access-Control-Allow-Methods': 'GET, POST, PUT, OPTIONS', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Max-Age': '600', 'Vary': 'Origin' } });
        }
        if(path==='/push/config'&&req.method==='GET'){
          if(!allowed)return json({error:'Origin not allowed'},403);
          const result=await pushConfiguration(env);const headers=new Headers(result.headers);headers.set('Access-Control-Allow-Origin',env.ALLOWED_ORIGIN);headers.set('Vary','Origin');return new Response(result.body,{status:result.status,headers});
        }
        const result = await handlePushApi(req, env);
        if (!allowed) return result;
        const headers = new Headers(result.headers);
        headers.set('Access-Control-Allow-Origin', env.ALLOWED_ORIGIN);
        headers.set('Vary', 'Origin');
        return new Response(result.body, { status: result.status, headers });
      }
      if(path==="/health"&&req.method==="GET")return health(env);
      if(path==="/"&&req.method==="GET")return json({service:"Saco Coast Watch Alerts",status:"Owner-only email pilot; no public signup or active coastal notifications",pilot:"/pilot"});
      if(path==="/alerts"&&req.method==="GET")return alertForm(env);
      if(path==="/alerts/subscribe"&&req.method==="POST")return subscribeEmail(req,env);
      if(path==="/alerts/confirm"&&["GET","POST"].includes(req.method))return confirmEmail(req,env);
      if(path==="/alerts/unsubscribe"&&["GET","POST"].includes(req.method))return unsubscribeEmail(req,env);
      if(path==="/alerts/manage"&&req.method==="GET")return managementForm(env);
      if(path==="/alerts/manage/request"&&req.method==="POST")return managementRequest(req,env);
      if(path==="/alerts/manage/edit"&&["GET","POST"].includes(req.method))return managementEdit(req,env);
      if(path==="/alerts/privacy"&&req.method==="GET")return alertLegal(env,true);
      if(path==="/alerts/terms"&&req.method==="GET")return alertLegal(env,false);
      if(path==="/pilot"&&req.method==="GET")return landing(req,env);
      if(path==="/pilot/data"&&req.method==="GET")return pilotData();
      if(path==="/pilot/thresholds"&&req.method==="GET")return pilotThresholds();
      if(path==="/pilot/engine-check"&&req.method==="GET")return pilotEngineCheck();
      if(path==="/pilot/test-alert-email"&&req.method==="GET")return testAlertForm(env);
      if(path==="/pilot/test-alert-email"&&req.method==="POST")return sendSimulatedOwnerAlert(req,env);
      if(path==="/pilot/signup"&&req.method==="POST")return requestConfirmation(req,env);
      if(path==="/pilot/confirm"&&["GET","POST"].includes(req.method))return confirm(req,env);
      return json({error:"Not found; public signup and notifications are disabled."},404);
    }catch(e){console.error("Pilot Worker error",String(e));return json({error:"Service temporarily unavailable"},503);}
  },
  async scheduled(_event,env,ctx){
    const cron=_event?.cron||REFRESH_CRON;
    // Cloudflare's independent Cron dispatches the public refresh/history events.
    // The repository's GitHub schedules remain a backup path.
    if(cron===REFRESH_CRON||cron==='*/15 * * * *'){
      ctx.waitUntil(dispatchForCron(env,cron).then(result=>{
        if(result.status==='failed')console.error('SacoCast repository dispatch failed',result.eventType,result.reason);
        else if(result.status==='disabled')console.warn('SacoCast repository dispatch is disabled: scheduler token is not configured');
        else console.log('SacoCast repository dispatch',result.eventType,result.status);
        return result;
      }));
    }
    // Push processing fails independently; it must never prevent the existing email checker.
    // The second Cron trigger is history-only and must not duplicate notification delivery.
    if(cron!==REFRESH_CRON)return;
    const loadMeasurements=createThresholdMeasurementLoader();
    // Telemetry is best-effort: an absent migration must never stop delivery.
    const observe=async(channel,job)=>{
      try {await recordCron(env.DB,channel,'running');}
      catch(error){console.warn('Cron telemetry unavailable',channel,String(error?.message||error).slice(0,100));return job();}
      let result;
      try {result=await job();}
      catch(error){
        try{await recordCron(env.DB,channel,'failed');}catch(_){}
        throw error;
      }
      try{await recordCron(env.DB,channel,'healthy');}
      catch(error){console.warn('Cron completion telemetry unavailable',channel,String(error?.message||error).slice(0,100));}
      return result;
    };
    ctx.waitUntil(Promise.allSettled([
      observe('email',()=>runLiveEmailChecks(env,loadMeasurements)),
      observe('threshold_push',()=>livePushThresholdChecks(env,loadMeasurements)),
      env.PUSH_EVENTS_ENABLED==='true'
        ?observe('event_push',()=>processCoastalPushEvents(env))
        :Promise.resolve().then(async()=>{try{await recordCron(env.DB,'event_push','disabled');}catch(_){};}),
    ]).then(results=>{
      for(let i=0;i<results.length;i++)if(results[i].status==='rejected')
        console.error('Cron channel failed',['email','threshold_push','event_push'][i],String(results[i].reason?.message||results[i].reason).slice(0,160));
      return results;
    }));
  }
};
