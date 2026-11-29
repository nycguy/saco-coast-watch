'use strict';
// Adapter only: keep the prototype visual shell, but use the exact production
// webcam modules and their lifecycle/fallback contracts.
(function(){
  const root=document.querySelector('.cameras'); if(!root)return;
  root.classList.add('camera-hub');
  const tabs=root.querySelectorAll('.camera-tab');
  tabs.forEach(tab=>{tab.classList.add('camera-choice');tab.dataset.camera=tab.dataset.camera==='abellona'?'abellona-camera':'ferry-camera';});
  const grid=root.querySelector('.camera-grid'); grid.classList.add('camera-panels');
  const ferry=grid.querySelector('[data-panel="ferry"]'),abellona=grid.querySelector('[data-panel="abellona"]');
  ferry.classList.add('ferry-camera');abellona.classList.add('ferry-camera','abellona-camera');
  const preview=document.createElement('div');preview.id='ferryPreview';preview.className='camera-preview';preview.hidden=true;preview.innerHTML='<img id="ferryPreviewImage" hidden alt="Latest Ferry Beach shoreline camera preview for visual coastal context"><span id="ferryPreviewTime">Loading latest shoreline fallback…</span>';ferry.querySelector('.camera-frame').append(preview);
  const archive=document.createElement('div');archive.id='ferryArchive';archive.hidden=true;archive.innerHTML='<div class="ferry-archive-head"><strong>Saved event images</strong><button type="button" class="camera-tab" id="ferryReturnLive">Return to live</button></div><div id="ferryArchiveThumbs"></div><input type="range" id="ferryArchiveRange" min="0" max="0" value="0" step="1"><div id="ferryArchiveTime">Choose a saved image above.</div><div id="ferryArchiveReason"></div><div id="ferryArchiveContext"></div>';ferry.append(archive);
  const archiveStatus=document.createElement('p');archiveStatus.id='ferryArchiveStatus';archiveStatus.hidden=true;ferry.append(archiveStatus);
  const iframe=document.getElementById('abellonaVideo');iframe.id='abellonaPlayer';iframe.dataset.src=iframe.src;iframe.src='about:blank';
  const gate=document.createElement('div');gate.id='abellonaPlayerGate';gate.className='camera-fallback';gate.innerHTML='<span id="abellonaGateMessage">Live video starts when this camera is near the screen.</span><button id="abellonaWatchLive" class="camera-tab" type="button" hidden>Watch Live</button>';iframe.parentElement.append(gate);
  const abellonaStatus=abellona.querySelector('.camera-status');if(abellonaStatus)abellonaStatus.id='abellonaStatus';
  window.hasNumericValue=value=>value!==null&&value!==undefined&&value!==''&&Number.isFinite(Number(value));
  window.getGeneratedJSON=async path=>{const url=String(path).startsWith('data/')?'../'+path:'../data/'+path;const r=await fetch(url+'?camera-module='+Date.now(),{cache:'no-store'});if(!r.ok)throw Error(path+' HTTP '+r.status);return r.json();};
})();
