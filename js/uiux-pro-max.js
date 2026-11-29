'use strict';
(function(){
 const toggle=document.getElementById('uiuxMotionToggle');
 if(!toggle)return;
 const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
 const saved=(()=>{try{return localStorage.getItem('sacocast-uiux-motion');}catch(_err){return null;}})();
 const initial=saved?saved==='on':!reduced.matches;
 function setMotion(enabled){
  const on=Boolean(enabled)&&!reduced.matches;
  document.body.classList.toggle('uiux-motion-off',!on);
  toggle.setAttribute('aria-pressed',String(on));
  toggle.textContent='Motion: '+(on?'on':'off');
  try{localStorage.setItem('sacocast-uiux-motion',on?'on':'off');}catch(_err){}
 }
 setMotion(initial);
 toggle.addEventListener('click',()=>setMotion(document.body.classList.contains('uiux-motion-off')));
 reduced.addEventListener?.('change',event=>setMotion(event.matches?false:!document.body.classList.contains('uiux-motion-off')));
})();
