const body=document.body;const motionButton=document.querySelector('#motionToggle');const details=document.querySelector('#details');const refresh=document.querySelector('#refresh');
function setMotion(on){body.classList.toggle('motion-off',!on);motionButton.setAttribute('aria-pressed',String(on));motionButton.textContent=`Motion: ${on?'on':'off'}`;localStorage.setItem('sacocast-motion',on?'on':'off')}
const saved=localStorage.getItem('sacocast-motion');setMotion(saved?saved==='on':!matchMedia('(prefers-reduced-motion: reduce)').matches);motionButton.addEventListener('click',()=>setMotion(body.classList.contains('motion-off')));
details.addEventListener('click',()=>{const n=document.querySelector('.notice');n.animate?.([{backgroundColor:'#4b391caa'},{backgroundColor:'#6a5124aa'},{backgroundColor:'#4b391caa'}],{duration:650});});
refresh.addEventListener('click',()=>{refresh.disabled=true;refresh.firstChild.textContent='Sources refreshed ';setTimeout(()=>{refresh.disabled=false;refresh.firstChild.textContent='Refresh sources ';},900)});

async function loadGeneratedFeeds(){
  const sourceState=document.querySelector('#sourceState');
  try{
    const [windResponse,alertsResponse]=await Promise.all([fetch('../data/wind.json'),fetch('../data/coastal-alerts.json')]);
    if(!windResponse.ok||!alertsResponse.ok) throw new Error('generated feed unavailable');
    const [wind,alerts]=await Promise.all([windResponse.json(),alertsResponse.json()]);
    const buoy=wind?.stations?.['44007'];
    const features=Array.isArray(alerts?.features)?alerts.features:[];
    if(buoy && Number.isFinite(Number(buoy.wind_speed_mph))){
      document.querySelector('#windValue').innerHTML=`${Number(buoy.wind_speed_mph).toFixed(0)} <small>mph</small>`;
      document.querySelector('#windTrend').textContent=Number.isFinite(Number(buoy.wind_gust_mph))?`Gusts to ${Number(buoy.wind_gust_mph).toFixed(0)} mph`:'Current reading';
      document.querySelector('#windDetail').textContent=`${buoy.wind_direction_compass||'Direction unavailable'} · generated marine feed`;
    }
    if(features.length){document.querySelector('#alertHeading').textContent=`${features.length} official coastal alert${features.length===1?'':'s'} active`;document.querySelector('#alertSummary').textContent='Review the latest NWS alert details before making a coastal decision.';}
    else if(alerts?.error){document.querySelector('#alertHeading').textContent='Coastal alert feed unavailable';document.querySelector('#alertSummary').textContent='The alert feed did not return data. Missing data is not an all-clear.';}
    else{document.querySelector('#alertHeading').textContent='No official coastal alerts';document.querySelector('#alertSummary').textContent='The generated NWS alert feed returned no active features.';}
    sourceState.textContent=`Generated feeds checked · ${features.length} active alert${features.length===1?'':'s'}`;
  }catch(error){sourceState.textContent='Generated feeds unavailable · showing safe fallback states';document.querySelector('#alertHeading').textContent='Coastal alert feed unavailable';document.querySelector('#alertSummary').textContent='The feed could not be read. Missing data is not an all-clear.';}
}
loadGeneratedFeeds();
