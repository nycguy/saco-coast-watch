'use strict';
const MARINE_FORECAST_URL='https://api.weather.gov/products/types/CWF/locations/GYX/latest';
const MARINE_FORECAST_MAX_AGE=6*60*60*1000;
function marineForecastError(reason){return {status:'unavailable',reason,source_url:MARINE_FORECAST_URL,periods:[],original_text:''};}
function marineForecastSection(text,zoneId='ANZ154'){
 const normalized=String(text||'').replace(/\r/g,'');
 const header=new RegExp('(?:^|\\n)'+zoneId+'-\\d{6}-\\s*Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out\\s*25 NM-','i');
 const match=header.exec(normalized);if(!match)return null;
 const end=normalized.indexOf('\n$$',match.index);const section=normalized.slice(match.index,end<0?normalized.length:end);
 const periodRegex=/(?:^|\n)\.([A-Z][A-Z ]*(?: NIGHT)?)\.\.\.([\s\S]*?)(?=\n\.[A-Z][A-Z ]*(?: NIGHT)?\.\.\.|\n\$\$|$)/g;
 const periods=[];let periodMatch;
 while((periodMatch=periodRegex.exec(section))){const raw=periodMatch[2].replace(/\s+/g,' ').trim();if(raw)periods.push(marineForecastPeriod(periodMatch[1],raw));}
 return {zone_id:zoneId,zone_description:'Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out 25 NM',original_text:section.trim(),periods};
}
function marineForecastPeriod(label,raw){
 const sentences=raw.split(/(?<=\.)\s+/).map(value=>value.trim()).filter(Boolean);
 const wind=sentences.find(value=>/\bwinds?\b/i.test(value))||null;
 const seas=sentences.find(value=>/^Seas\b/i.test(value))||null;
 const waveDetail=sentences.find(value=>/^Wave Detail:/i.test(value))||null;
 const weather=sentences.filter(value=>/\b(chance of|showers?|rain|snow|fog|thunder|vsby|visibility)\b/i.test(value)).join(' ')||null;
 return {label,native_interval_label:label,wind,seas,wave_detail:waveDetail,weather,raw_text:raw};
}
function validateMarineForecastPayload(payload,profile,at=Date.now()){
 if(!payload||typeof payload!=='object'||typeof payload.productText!=='string'||/<(?:html|!doctype)\b/i.test(payload.productText))return marineForecastError('Expected an NWS CWF JSON product, not HTML or an empty response.');
 if(payload.productCode!=='CWF'||payload.issuingOffice!=='KGYX')return marineForecastError('NWS product identity is not the verified Gray CWF source.');
 const issued=Date.parse(payload.issuanceTime||'');if(!Number.isFinite(issued)||issued>at+10*60000)return marineForecastError('Forecast issuance time is missing or future-dated.');
 const zoneId=profile?.forecast?.marine_zone?.id;if(zoneId!=='ANZ154')return marineForecastError('The selected profile has no verified applicable ANZ154 marine zone.');
 const section=marineForecastSection(payload.productText,zoneId);if(!section||!section.periods.length)return marineForecastError('The official product did not contain the expected ANZ154 forecast section.');
 const stale=at-issued>MARINE_FORECAST_MAX_AGE;
 return {status:stale?'stale':'available',reason:stale?'Official forecast issuance is older than the six-hour interpretation window.':null,source_url:MARINE_FORECAST_URL,product_id:payload.id||null,issued_at:new Date(issued).toISOString(),zone_id:zoneId,zone_description:section.zone_description,periods:section.periods,original_text:section.original_text};
}
function renderMarineForecast(){
 const panel=$('marineForecastPanel'),status=$('marineForecastStatus'),periods=$('marineForecastPeriods'),original=$('marineForecastOriginal'),meta=$('marineForecastMeta'),profile=selectedLocationProfile(),forecast=state.marineForecast;
 if(!panel)return;panel.hidden=false;if(!profile||!forecast){if(status)status.textContent='Unavailable';if(meta)meta.textContent='No verified official marine forecast is available for the selected profile.';return;}
 if(status){status.textContent=forecast.status==='available'?'Official · Recent':forecast.status==='stale'?'Official · Stale':'Unavailable';status.className='marine-tag '+(forecast.status==='available'?'good':forecast.status==='stale'?'stale':'bad');}
 if(meta)meta.textContent=forecast.issued_at?'NWS Gray CWF · '+forecast.zone_id+' · issued '+dayTime(Date.parse(forecast.issued_at))+' ET · '+(forecast.reason||'Native named periods; no hourly values inferred.'):'NWS Gray CWF · '+(forecast.reason||'Unavailable');
 if(periods){periods.replaceChildren();for(const item of forecast.periods||[]){const article=document.createElement('article');article.className='marine-forecast-period';const title=document.createElement('h5');title.textContent=item.native_interval_label;article.append(title);for(const [label,value] of [['Wind',item.wind],['Seas',item.seas],['Wave Detail',item.wave_detail],['Marine weather / visibility',item.weather]])if(value){const p=document.createElement('p');const strong=document.createElement('strong');strong.textContent=label+': ';p.append(strong,value);article.append(p);}periods.append(article);}}
 if(original)original.textContent=forecast.original_text||'Original official forecast text unavailable.';
}
async function loadMarineForecast(){
 const profile=selectedLocationProfile();state.marineForecast=null;renderMarineForecast();if(!profile?.forecast?.marine_zone?.id){state.marineForecast=marineForecastError('No verified marine zone is assigned to this location.');renderMarineForecast();return;}
 try{const response=await fetch(MARINE_FORECAST_URL,{cache:'no-store',headers:{Accept:'application/ld+json, application/json'}});if(!response.ok)throw Error('HTTP '+response.status);const contentType=(response.headers.get('content-type')||'').toLowerCase();if(contentType.includes('text/html'))throw Error('Expected an NWS CWF JSON product, not HTML.');const payload=await response.json();state.marineForecast=validateMarineForecastPayload(payload,profile,now());}
 catch(error){state.marineForecast=marineForecastError('Official marine forecast unavailable: '+String(error?.message||error));}
 renderMarineForecast();
}
window.SacoMarineForecast={marineForecastSection,marineForecastPeriod,validateMarineForecastPayload,marineForecastError};
