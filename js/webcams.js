/* Both webcams load their live streams automatically. Ferry Beach uses native HLS on Safari
   and hls.js elsewhere, with the generated same-origin still retained only as a fallback. */
(function(){
  'use strict';
  const dataPath=path=>document.documentElement.dataset.prototype==='true'?'../'+path:path;
  const stream='https://stage-ams.srv.axds.co/stream/adaptive/neracoos/ferrybeach_north/hls.m3u8';
  const ferryPreview=document.getElementById('ferryPreview');
  const ferryPreviewImage=document.getElementById('ferryPreviewImage');
  const ferryPreviewTime=document.getElementById('ferryPreviewTime');
  const ferryVideo=document.getElementById('ferryVideo');
  const ferryStatus=document.getElementById('ferryStatus');
  const ferryArchive=document.getElementById('ferryArchive');
  const ferryArchiveRange=document.getElementById('ferryArchiveRange');
  const ferryArchiveThumbs=document.getElementById('ferryArchiveThumbs');
  const ferryArchiveCount=document.getElementById('ferryArchiveCount');
  const ferryArchiveTime=document.getElementById('ferryArchiveTime');
  const ferryArchiveReason=document.getElementById('ferryArchiveReason');
  const ferryArchiveContext=document.getElementById('ferryArchiveContext');
  const ferryArchiveStatus=document.getElementById('ferryArchiveStatus');
  const ferryReturnLive=document.getElementById('ferryReturnLive');
  let archiveBase=dataPath('data/webcams/ferry-history/');
  let hls=null,archiveFrames=[],ferryStarted=false,ferryListenersAttached=false,hubVisible=false,archiveSelected=false,selectedCamera=document.querySelector('.camera-choice.active')?.dataset.camera||'ferry-camera';

  function etTime(value){
    const t=Date.parse(value||'');
    if(!Number.isFinite(t))return 'recently';
    return new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hour:'numeric',minute:'2-digit',month:'short',day:'numeric'}).format(new Date(t))+' ET';
  }
  function setStatus(node,text,isWarning){
    if(!node)return;
    node.textContent=text;
    node.classList.toggle('warn',Boolean(isWarning));
  }
  function preloadPreview(cam,imgId,timeId,statusId,liveNode){
    const img=document.getElementById(imgId),time=document.getElementById(timeId),status=document.getElementById(statusId);
    if(!img||!time)return Promise.resolve();
    if(!cam||cam.status!=='ok'||!cam.image){
      time.textContent='Latest preview unavailable · live camera remains available';
      if(!liveNode||liveNode.hidden)setStatus(status,'Latest still image is unavailable. You can still open the live camera.',true);
      return Promise.resolve();
    }
    const capturedAt=Date.parse(cam.fetched_at||'');
    if(!Number.isFinite(capturedAt)||capturedAt>Date.now()+5*60*1000||Date.now()-capturedAt>30*60*1000){
      time.textContent=Number.isFinite(capturedAt)?'Latest preview is older than 30 minutes · live camera remains available':'Latest preview time unavailable · live camera remains available';
      if(!liveNode||liveNode.hidden)setStatus(status,'The saved camera preview is stale or has no valid capture time. The live camera remains available.',true);
      return Promise.resolve();
    }
    return new Promise(resolve=>{
      const probe=new Image();
      probe.decoding='async';
      probe.onload=()=>{
        img.src=probe.src;img.hidden=false;
        time.textContent='Latest preview fetched '+etTime(cam.fetched_at);
        if(!liveNode||liveNode.hidden)setStatus(status,'Latest camera preview loaded. Tap Watch live for the video stream.',false);
        resolve();
      };
      probe.onerror=()=>{
        time.textContent='Latest preview could not load · live camera remains available';
        if(!liveNode||liveNode.hidden)setStatus(status,'Latest still image could not load. You can still open the live camera.',true);
        resolve();
      };
      const sep=cam.image.includes('?')?'&':'?';
      probe.src=cam.image.startsWith('data:image/')?cam.image:cam.image+sep+'v='+encodeURIComponent(cam.fetched_at||Date.now());
    });
  }
  async function loadWebcamPreviews(){
    try{
      const m=await getGeneratedJSON('data/webcams/webcams.json',12000);
      await preloadPreview(m.cameras?.ferry_beach,'ferryPreviewImage','ferryPreviewTime','ferryStatus',ferryVideo);
    }catch(err){
      console.warn('Saco Coast Watch webcam previews:',err);
      const ft=document.getElementById('ferryPreviewTime');
      if(ft)ft.textContent='Latest preview unavailable · live camera remains available';
      if(ferryVideo?.hidden)setStatus(ferryStatus,'Latest still image is unavailable. You can still open the live camera.',true);
    }
  }
  function renderArchiveContext(frame){
    if(!ferryArchiveContext)return;
    const c=frame?.context||{},rows=[
      ['Event',c.event],['Phase',c.phase],['Impact',c.impact],
      ['Water level',hasNumericValue(c.water_level_ft)?Number(c.water_level_ft).toFixed(2)+' ft MLLW':null],
      ['Difference From Predicted Tide',hasNumericValue(c.residual_ft)?(Number(c.residual_ft)>=0?'+':'')+Number(c.residual_ft).toFixed(2)+' ft':null],
      ['Waves',hasNumericValue(c.wave_height_ft)?Number(c.wave_height_ft).toFixed(1)+' ft':null],
      ['Dominant period',hasNumericValue(c.dominant_period_sec)?Number(c.dominant_period_sec).toFixed(1)+' sec':null],
      ['Gust',hasNumericValue(c.gust_mph)?Math.round(c.gust_mph)+' mph':null]
    ].filter(([,value])=>value);
    ferryArchiveContext.replaceChildren();ferryArchiveContext.hidden=!rows.length;
    for(const [label,value] of rows){const d=document.createElement('div'),span=document.createElement('span'),strong=document.createElement('strong');span.textContent=label;strong.textContent=value;d.append(span,strong);ferryArchiveContext.append(d);}
  }
  function archiveImageUrl(frame){
    return archiveBase+encodeURIComponent(frame.file)+'?v='+encodeURIComponent(frame.captured_at||'');
  }
  function plainArchiveReason(value){
    return String(value||'')
      .replace(/Portland water-level residual is\s*/i,'Portland water was ')
      .replace(/24-hour Portland residual reached\s*/i,'Highest water above the predicted tide in the past 24h was ')
      .replace(/residual/gi,'water above predicted tide');
  }
  function setActiveArchiveThumb(index){
    if(!ferryArchiveThumbs)return;
    ferryArchiveThumbs.querySelectorAll('.ferry-archive-thumb').forEach((button,i)=>{
      const active=i===index;
      button.classList.toggle('active',active);
      button.setAttribute('aria-pressed',active?'true':'false');
    });
  }
  function renderArchiveThumbnails(){
    if(!ferryArchiveThumbs)return;
    ferryArchiveThumbs.replaceChildren();
    archiveFrames.forEach((frame,index)=>{
      const button=document.createElement('button');
      button.type='button';
      button.className='ferry-archive-thumb';
      button.setAttribute('aria-pressed','false');
      button.setAttribute('aria-label','View saved Ferry Beach image from '+etTime(frame.captured_at));
      const img=document.createElement('img');
      img.src=archiveImageUrl(frame);
      img.loading='lazy';
      img.alt='Saved Ferry Beach shoreline image from '+etTime(frame.captured_at);
      const meta=document.createElement('span');
      const time=document.createElement('strong');time.textContent=etTime(frame.captured_at);
      const detail=document.createElement('small');
      const c=frame.context||{};
      detail.textContent=c.impact&&c.phase?c.impact+' · '+c.phase:'Saved event image';
      meta.append(time,detail);
      button.append(img,meta);
      button.addEventListener('click',()=>showArchivedFrame(index));
      ferryArchiveThumbs.append(button);
    });
  }
  function showArchivedFrame(index){
    const frame=archiveFrames[index];
    if(!frame||!ferryPreviewImage||!ferryPreview)return;
    archiveSelected=true;
    try{ferryVideo.pause();}catch(_err){}
    ferryVideo.hidden=true;
    ferryPreview.hidden=false;
    ferryPreviewImage.hidden=false;
    ferryPreviewImage.src=archiveImageUrl(frame);
    if(ferryPreviewTime)ferryPreviewTime.textContent='Archived storm frame · '+etTime(frame.captured_at);
    if(ferryArchiveTime)ferryArchiveTime.textContent=etTime(frame.captured_at);
    if(ferryArchiveReason)ferryArchiveReason.textContent=(frame.reasons||[]).slice(0,2).map(plainArchiveReason).join(' · ');
    if(ferryArchiveRange)ferryArchiveRange.value=String(index);
    setActiveArchiveThumb(index);
    renderArchiveContext(frame);
  }
  function returnFerryLive(){
    archiveSelected=false;
    setActiveArchiveThumb(-1);
    if(ferryArchiveTime)ferryArchiveTime.textContent='Choose a saved image above.';
    if(ferryArchiveReason)ferryArchiveReason.textContent='';
    renderArchiveContext(null);
    if(ferryPreview)ferryPreview.hidden=true;
    if(ferryVideo)ferryVideo.hidden=false;
    if(!ferryStarted)connectFerryLive();
    if(ferryVideo)ferryVideo.play().catch(()=>setStatus(ferryStatus,'Live stream loaded. Press Play on the video for current conditions.',false));
  }
  async function loadFerryArchive(){
    if(!ferryArchive)return;
    try{
      const {delivery}=await getPublicationModule();
      const pinned=await delivery.archive();
      archiveBase=pinned?.base||dataPath('data/webcams/ferry-history/');
      const r=pinned?{ok:true,json:async()=>pinned.doc}:await fetch(dataPath('data/webcams/ferry-history/index.json')+'?t='+Date.now(),{cache:'no-store'});
      if(!r.ok){if(r.status===404){ferryArchive.hidden=true;if(ferryArchiveStatus){ferryArchiveStatus.hidden=false;ferryArchiveStatus.textContent='Saved event-image archive is not available. The live camera remains available.';}return;}throw Error('archive manifest HTTP '+r.status);}
      const doc=await r.json();
      const archive=SacoPresentation.recentArchiveFrames(doc,Date.now());archiveFrames=archive.frames;
      if(!archiveFrames.length){if(archiveSelected)returnFerryLive();ferryArchive.hidden=true;if(ferryArchiveStatus){ferryArchiveStatus.hidden=false;ferryArchiveStatus.textContent='No event images were captured during the current '+archive.hours+'-hour archive window.';}return;}
      if(ferryArchiveStatus)ferryArchiveStatus.hidden=true;
      ferryArchive.hidden=false;
      renderArchiveThumbnails();
      ferryArchiveRange.min='0';ferryArchiveRange.max=String(archiveFrames.length-1);ferryArchiveRange.value=String(archiveFrames.length-1);
      ferryArchiveRange.hidden=archiveFrames.length<=6;
      ferryArchiveCount.textContent=archiveFrames.length+' saved image'+(archiveFrames.length===1?'':'s')+' from the past '+archive.hours+'h';
      ferryArchiveTime.textContent='Choose a saved image above.';
      ferryArchiveReason.textContent='';
      renderArchiveContext(null);
      setActiveArchiveThumb(-1);
    }catch(err){
      console.warn('Saco Coast Watch Ferry Beach archive:',err);
      ferryArchive.hidden=true;
      if(ferryArchiveStatus){ferryArchiveStatus.hidden=false;ferryArchiveStatus.textContent='Saved event-image history is temporarily unavailable. The live camera remains available.';}
    }
  }
  if(ferryArchiveRange)ferryArchiveRange.addEventListener('input',()=>showArchivedFrame(Number(ferryArchiveRange.value)));
  if(ferryReturnLive)ferryReturnLive.addEventListener('click',returnFerryLive);

  function ferryUnavailable(){
    if(selectedCamera!=='ferry-camera'){try{ferryVideo.pause();}catch(_err){}return;}
    if(hls){hls.destroy();hls=null;}
    ferryStarted=false;
    setStatus(ferryStatus,'Live stream unavailable here. Showing the latest captured shoreline still when available.',true);
    try{ferryVideo.pause();}catch(_err){}
    ferryVideo.hidden=true;
    if(ferryPreview)ferryPreview.hidden=false;
  }
  function playWhenReady(){
    if(archiveSelected||selectedCamera!=='ferry-camera'||!hubVisible){try{ferryVideo.pause();}catch(_err){}return;}
    if(ferryPreview)ferryPreview.hidden=true;
    ferryVideo.hidden=false;
    ferryVideo.play().catch(()=>setStatus(ferryStatus,'Live stream loaded. Press Play on the video for current conditions.',false));
  }
  function connectFerryLive(){
    if(!ferryVideo||!ferryStatus||ferryStarted||selectedCamera!=='ferry-camera')return;
    ferryStarted=true;
    setStatus(ferryStatus,'Connecting to the Ferry Beach live stream…',false);
    if(!ferryListenersAttached){
      ferryVideo.addEventListener('playing',()=>setStatus(ferryStatus,'Live camera playing · stream may be delayed.',false));
      ferryVideo.addEventListener('waiting',()=>setStatus(ferryStatus,'Loading live video…',false));
      ferryVideo.addEventListener('error',ferryUnavailable);
      ferryListenersAttached=true;
    }
    if(ferryVideo.canPlayType('application/vnd.apple.mpegurl')){
      ferryVideo.src=stream;
      ferryVideo.load();
      playWhenReady();
      return;
    }
    function connect(){
      if(!window.Hls||!window.Hls.isSupported()){ferryUnavailable();return;}
      hls=new window.Hls({liveSyncDurationCount:3,enableWorker:true});
      hls.on(window.Hls.Events.MANIFEST_PARSED,playWhenReady);
      hls.on(window.Hls.Events.ERROR,(_event,data)=>{if(data&&data.fatal)ferryUnavailable();});
      hls.loadSource(stream);
      hls.attachMedia(ferryVideo);
    }
    if(window.Hls){connect();return;}
    const loader=document.createElement('script');
    loader.src='https://cdn.jsdelivr.net/npm/hls.js@1/dist/hls.min.js';
    loader.async=true;
    loader.onload=connect;
    loader.onerror=ferryUnavailable;
    document.head.appendChild(loader);
  }
  function activateFerry(){if(hubVisible&&selectedCamera==='ferry-camera')connectFerryLive();}
  function deactivateFerry(){
    if(hls){hls.destroy();hls=null;}
    if(!ferryStarted)return;
    try{ferryVideo.pause();}catch(_err){}
    ferryVideo.removeAttribute('src');
    ferryVideo.load();
    ferryStarted=false;
  }
  window.SacoFerryCamera={activate:activateFerry,deactivate:deactivateFerry};
  document.addEventListener('sacocast:camera-selected',event=>{
    selectedCamera=event.detail?.camera==='abellona-camera'?'abellona-camera':'ferry-camera';
    if(selectedCamera==='ferry-camera')activateFerry();else deactivateFerry();
  });
  document.addEventListener('sacocast:publication',()=>loadWebcamPreviews());
  loadWebcamPreviews();
  loadFerryArchive();
  const hub=document.querySelector('.camera-hub');
  if(hub&&'IntersectionObserver'in window){
    const observer=new IntersectionObserver(entries=>{if(entries.some(entry=>entry.isIntersecting)){hubVisible=true;activateFerry();observer.disconnect();}},{rootMargin:'250px 0px'});
    observer.observe(hub);
  }else{hubVisible=true;activateFerry();}
  setInterval(()=>{if(!document.hidden){loadWebcamPreviews();loadFerryArchive();}},5*60*1000);
  window.addEventListener('pagehide',()=>{if(hls)hls.destroy();});
})();
