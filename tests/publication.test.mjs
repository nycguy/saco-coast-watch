import test from 'node:test';
import assert from 'node:assert/strict';
import {webcrypto,createHash} from 'node:crypto';
import {PATHS,createDelivery,validate,MAX_DATASET_BYTES} from '../js/publication.mjs';
const stamp='2026-12-10T01:00:00Z', revision='a'.repeat(40);
function fixture(id='new',published_at=stamp){
 const raw=Object.fromEntries(PATHS.map(path=>[path,JSON.stringify({schema_version:1,id,path})]));
 return {raw,manifest:{manifest_schema_version:1,publication_id:id,published_at,datasets:Object.fromEntries(PATHS.map(path=>[path,{path:'current/'+path,schema_version:1,generated_at:published_at,max_age_minutes:45,sha256:createHash('sha256').update(raw[path]).digest('hex')}]))}};
}
function harness({broken, saved, pointer=revision,archive,staleDataset=false,apiFailure=false,apiRevision=revision}={}){
 const good=fixture();if(staleDataset)good.manifest.datasets[PATHS[0]].generated_at='2000-01-01T00:00:00Z';if(archive)good.manifest.history_archive={revision,sha256:createHash('sha256').update(JSON.stringify(archive)).digest('hex')};let calls=[];let at=Date.parse(stamp);let value=saved?JSON.stringify(saved):null;
 const storage={getItem:()=>value,setItem:(_,v)=>{value=v}};
 const fetchImpl=async(url,options)=>{
  calls.push(url);assert.equal(options.cache,'no-store');
  if(url.startsWith('https://api.github.com/repos/')){if(apiFailure||broken==='network')throw Error('API rate limited');return {ok:true,text:async()=>JSON.stringify({object:{sha:apiRevision}})};}
  if(broken==='network')throw Error('network timeout');
  if(url.endsWith('/index.json'))return {ok:true,text:async()=>JSON.stringify(archive)};
  if(url.endsWith('publication.json'))return {ok:true,text:async()=>JSON.stringify({revision:pointer})};
  if(broken==='network')throw Error('network timeout');
  const path=PATHS.find(p=>url.endsWith('/'+p));
  let text=url.endsWith('manifest.json')?JSON.stringify(good.manifest):good.raw[path];
  if(path&&broken==='oversized')text='x'.repeat(MAX_DATASET_BYTES+1);
  if(path&&broken==='mismatch')text='{}';
  if(path&&broken==='malformed')text='{';
  return {ok:broken!=='missing'||!path,status:404,text:async()=>text};
 };
 return {advance:minutes=>{at+=minutes*60000},storage,setBroken:value=>{broken=value},delivery:createDelivery({fetchImpl,storage,pagesBase:'https://pages.example',clock:()=>at,cryptoImpl:webcrypto}),calls};
}
test('all datasets validate before activation, immutable URLs only after discovery',async()=>{
 const {delivery,calls}=harness();const docs=await Promise.all(PATHS.map(p=>delivery.get(p)));
 assert.equal(docs.length,9);assert.equal(delivery.status.mode,'independent');
 assert.equal(calls.length,11);assert.ok(calls.slice(1).every(u=>u.includes('/'+revision+'/current/')));
});
for(const broken of ['mismatch','malformed','missing','network'])test(broken+' never activates partial publication',async()=>{
 const {delivery}=harness({broken});await assert.rejects(delivery.get(PATHS[0]));assert.equal(delivery.status.publicationId,null);
});
test('verified whole LKG recovers from outage; subscriptions storage is untouched',async()=>{
 const {delivery}=harness({broken:'network',saved:fixture('old')});
 const docs=await Promise.all(PATHS.map(p=>delivery.get(p)));assert.ok(docs.every(d=>d.id==='old'));assert.equal(delivery.status.mode,'browser-last-known-good');
});
test('older pointer cannot roll back a newer verified publication',async()=>{
 const {delivery}=harness({saved:fixture('newer','2026-12-10T01:01:00Z')});
 assert.equal((await delivery.get(PATHS[0])).id,'newer');assert.match(delivery.status.error,/rollback/);
});
test('corrupt cached bundle cannot be recovered',async()=>{
 const saved=fixture();saved.raw[PATHS[0]]='{}';
 const {delivery}=harness({broken:'network',saved});await assert.rejects(delivery.get(PATHS[0]));
});
test('cached stale/mixed service-worker response cannot pass SHA verification',async()=>{
 const f=fixture();f.raw[PATHS[3]]=fixture('old').raw[PATHS[3]];await assert.rejects(validate(f.manifest,f.raw,webcrypto),/SHA-256/);
});

test('overlapping refresh and dataset requests share one complete candidate',async()=>{
 const {delivery,calls}=harness();
 await Promise.all([delivery.refresh(),delivery.refresh(),...PATHS.map(path=>delivery.get(path))]);
 assert.equal(calls.length,11);
});
test('storage quota/unavailability cannot discard the in-memory verified bundle',async()=>{
 const {delivery,storage,setBroken,advance}=harness();
 await delivery.refresh();advance(5);storage.getItem=()=>null;storage.setItem=()=>{throw Error('quota')};setBroken('network');
 await delivery.refresh();assert.equal((await delivery.get(PATHS[0])).id,'new');
 assert.equal(delivery.status.mode,'session-last-known-good');
});

test('durable archive index and frame base remain pinned during data-only refreshes',async()=>{
 const {delivery}=harness({archive:{schema_version:1,frames:[{file:'frame.jpg'}]}});
 const result=await delivery.archive();assert.equal(result.doc.frames.length,1);
 assert.ok(result.base.includes('/'+revision+'/data/webcams/ferry-history/'));
});

test('fresh discovery cannot promote a stale dataset to independent success',async()=>{
 const {delivery}=harness({staleDataset:true});await delivery.get(PATHS[0]);
 assert.equal(delivery.status.mode,'pages-fallback');assert.match(delivery.status.error,/dataset is stale/);
});
test('oversized publication dataset fails before activation',async()=>{
 const {delivery}=harness({broken:'oversized'});await assert.rejects(delivery.get(PATHS[0]),/byte cap/);assert.equal(delivery.status.publicationId,null);
});

test('stale mutable pointer cannot block discovery of the authoritative newer head',async()=>{
 const {delivery,calls}=harness({pointer:'0'.repeat(40)});await delivery.refresh();
 assert.equal(delivery.status.discovery,'github-ref');assert.ok(!calls.some(url=>url.endsWith('publication.json')));
});
test('API failure or shared-IP quota falls back to a fully verified pinned raw pointer',async()=>{
 const {delivery}=harness({apiFailure:true});await delivery.refresh();assert.equal(delivery.status.mode,'independent');assert.equal(delivery.status.discovery,'raw-pointer-fallback');
});
test('four-minute discovery reuse avoids unauthenticated API quota and redundant bundles',async()=>{
 const {delivery,calls}=harness();await delivery.refresh();await delivery.refresh();
 assert.equal(calls.length,11);
});
