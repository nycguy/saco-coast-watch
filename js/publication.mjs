// Each refresh activates a complete verified bundle; readers retain the prior bundle during validation.
export const BASE='https://raw.githubusercontent.com/nycguy/saco-coast-watch/data-delivery/current';
export const PATHS=['data/wind.json','data/coastal-alerts.json','data/hazards.json','data/wave-runup.json','data/coastal-intelligence.json','data/coastal-briefing.json','data/coastal-history.json','data/webcams/webcams.json','eastcast/data/snapshot.json'];
export const MAX_DATASET_BYTES=4*1024*1024;
export const MAX_PUBLICATION_BYTES=12*1024*1024;
const KEY='sacocast:verified-publication:v1';
export async function validate(manifest, raw, cryptoImpl=globalThis.crypto){
 if(manifest?.manifest_schema_version!==1||!manifest.publication_id||!Number.isFinite(Date.parse(manifest.published_at)))throw Error('Invalid publication manifest');
 const data={};
 for(const path of PATHS){
  const meta=manifest.datasets?.[path];
  if(!meta||meta.path!=='current/'+path||typeof raw[path]!=='string')throw Error('Incomplete publication: '+path);
  const digest=await cryptoImpl.subtle.digest('SHA-256',new TextEncoder().encode(raw[path]));
  const hash=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
  if(hash!==meta.sha256)throw Error('SHA-256 mismatch: '+path);
  const doc=JSON.parse(raw[path]);
  if(!doc||typeof doc!=='object'||Array.isArray(doc)||(meta.schema_version!=null&&doc.schema_version!==meta.schema_version))throw Error('Invalid dataset: '+path);
  data[path]=doc;
 }
 return data;
}
export function createDelivery({fetchImpl=globalThis.fetch,storage,pagesBase=new URL('../',import.meta.url).href,clock=Date.now,cryptoImpl=globalThis.crypto,onActivate=()=>{}}={}){
 if(storage===undefined)try{storage=globalThis.localStorage;}catch(_){}
 let active,pending,lastBundle,discoveredRevision,discoveredAt=0,apiRetryAt=0;const status={mode:'unknown',publicationId:null,error:null};
 async function text(url,maxBytes=MAX_DATASET_BYTES){const c=new AbortController(),t=setTimeout(()=>c.abort(),15000);try{const r=await fetchImpl(url,{cache:'no-store',signal:c.signal});if(!r.ok)throw Error('HTTP '+r.status);const declared=Number(r.headers?.get?.('content-length'));if(Number.isFinite(declared)&&declared>maxBytes)throw Error('Response exceeds byte cap');const value=await r.text();if(new TextEncoder().encode(value).byteLength>maxBytes)throw Error('Response exceeds byte cap');return value;}finally{clearTimeout(t);}}
 async function load(base,mode){
  const manifest=lastBundle?.base===base?lastBundle.manifest:JSON.parse(await text(base+(mode==='pages-fallback'?'/data/manifest.json':'/manifest.json')));
  const age=clock()-Date.parse(manifest.published_at);
  if(mode==='independent'&&(!Number.isFinite(age)||age< -300000||age>1800000))throw Error('Independent data manifest is stale');
  if(mode==='independent')for(const path of PATHS){
   const meta=manifest.datasets?.[path],generated=Date.parse(meta?.generated_at),limit=Number(meta?.max_age_minutes);
   const datasetAge=clock()-generated;
   if(!Number.isFinite(generated)||!Number.isFinite(limit)||limit<=0||datasetAge< -300000||datasetAge>limit*60000)throw Error('Independent dataset is stale: '+path);
  }
  if(lastBundle?.base===base)return {...lastBundle,mode};
  const raw=Object.fromEntries(await Promise.all(PATHS.map(async path=>[path,await text(base+'/'+path,MAX_DATASET_BYTES)])));
  const totalBytes=Object.values(raw).reduce((sum,value)=>sum+new TextEncoder().encode(value).byteLength,0);if(totalBytes>MAX_PUBLICATION_BYTES)throw Error('Publication exceeds aggregate byte cap');
  const data=await validate(manifest,raw,cryptoImpl);
  return {manifest,raw,data,mode,base};
 }
 async function activate(){
  let saved=lastBundle;try{const stored=JSON.parse(storage?.getItem(KEY)||'null');if(stored&&(!saved||Date.parse(stored.manifest.published_at)>Date.parse(saved.manifest.published_at)))saved=stored;}catch(_){}
  let bundle;
  try{
   let revision;
   try{
    if(discoveredRevision&&clock()-discoveredAt<240000){revision=discoveredRevision;}
    else{
     if(clock()<apiRetryAt)throw Error('API discovery retry cooling down');
     apiRetryAt=clock()+240000;
     const reference=JSON.parse(await text('https://api.github.com/repos/nycguy/saco-coast-watch/git/ref/heads/data-delivery'));
     revision=reference?.object?.sha;
     if(!/^[0-9a-f]{40}$/.test(revision))throw Error('Invalid authoritative publication revision');
     discoveredRevision=revision;discoveredAt=clock();
    }
    status.discovery='github-ref';
   }catch(apiError){
    const pointer=JSON.parse(await text(BASE+'/publication.json'));revision=pointer.revision;
    status.discovery='raw-pointer-fallback';
   }
   if(!/^[0-9a-f]{40}$/.test(revision))throw Error('Invalid publication revision');
   bundle=await load(BASE.replace('/data-delivery/current','/'+revision+'/current'),'independent');
   if(saved&&Date.parse(bundle.manifest.published_at)<Date.parse(saved.manifest.published_at))throw Error('Publication rollback rejected');
  }catch(e){
   bundle=null;
   status.error=String(e.message||e);
   if(saved){try{bundle={...saved,data:await validate(saved.manifest,saved.raw,cryptoImpl),mode:saved===lastBundle?'session-last-known-good':'browser-last-known-good'};}catch(_){}}
   if(!bundle)bundle=await load(pagesBase.replace(/\/$/,''),'pages-fallback');
  }
  Object.assign(status,{error:bundle.mode==='independent'?null:status.error,mode:bundle.mode,publicationId:bundle.manifest.publication_id,manifestPublishedAt:bundle.manifest.published_at,datasets:bundle.manifest.datasets});
  lastBundle=bundle;
  if(bundle.mode==='independent')try{storage?.setItem(KEY,JSON.stringify({manifest:bundle.manifest,raw:bundle.raw}));}catch(_){}
  return bundle.data;
 }
 function refresh(){
  if(pending)return pending;
  const previous=status.publicationId;
  pending=activate().then(data=>{active=Promise.resolve(data);if(status.publicationId!==previous)onActivate({...status});return data;}).catch(e=>{
   Object.assign(status,{mode:active?'session-last-known-good':'independent-unavailable',error:String(e.message||e)});
   throw e;
  }).finally(()=>{pending=null;});
  return pending;
 }
 async function archive(){
  await (pending||active||refresh());
  const meta=lastBundle.manifest.history_archive;
  if(!meta)return null;
  if(!/^[0-9a-f]{40}$/.test(meta.revision))throw Error('Invalid archive revision');
  const base=BASE.replace('/data-delivery/current','/'+meta.revision+'/data/webcams/ferry-history/');
  const raw=await text(base+'index.json');
  const digest=await cryptoImpl.subtle.digest('SHA-256',new TextEncoder().encode(raw));
  const hash=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
  if(hash!==meta.sha256)throw Error('Archive checksum mismatch');
  const doc=JSON.parse(raw);
  if(doc.schema_version!==1||!Array.isArray(doc.frames))throw Error('Invalid archive index');
  return {doc,base};
 }
 return {status,refresh,archive,get:async path=>{
  if(!PATHS.includes(path))throw Error('Unknown dataset');
  try{return (await (pending||active||refresh()))[path];}
  catch(e){if(active)return (await active)[path];throw e;}
 }};
}
export const delivery=createDelivery({onActivate:status=>{if(typeof document!=='undefined')document.dispatchEvent(new CustomEvent('sacocast:publication',{detail:status}));}});
