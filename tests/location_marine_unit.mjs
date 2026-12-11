import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const registry=JSON.parse(fs.readFileSync(new URL('../data/locations/v1.json',import.meta.url),'utf8'));
const locationContext={window:{},state:{},localStorage:{value:null,setItem(_key,value){this.value=value;},getItem(){return this.value;}}};
vm.runInNewContext(fs.readFileSync(new URL('../js/location-profiles.js',import.meta.url),'utf8'),locationContext);
const marineContext={window:{}};
vm.runInNewContext(fs.readFileSync(new URL('../js/marine-forecast.js',import.meta.url),'utf8'),marineContext);
const locations=locationContext.window.SacoLocationProfiles;
const marine=marineContext.window.SacoMarineForecast;
const sampleText=`
ANZ154-111100-
Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out
25 NM-
502 PM EST Thu Dec 10 2026

...SMALL CRAFT ADVISORY IN EFFECT FROM FRIDAY MORNING THROUGH
SATURDAY EVENING...

.TONIGHT...NE winds around 5 kt, increasing to 10 to 15 kt with gusts up to 20 kt. Seas 1 foot or less, then around 2 ft after midnight. Wave Detail: NE 2 ft at 3 seconds. A slight chance of showers towards daybreak.
.FRI...N winds 10 to 15 kt with gusts up to 25 kt. Seas 2 to 3 ft. Wave Detail: NE 3 ft at 4 seconds. A chance of showers.
.SAT...NW winds 5 to 10 kt. Seas 3 to 5 ft. Rain likely.

$$
`;
const profile=registry.locations.find(item=>item.id==='ferry-beach-saco');

test('versioned registry validates supported locations and keeps Camp Ellis geometry unverified',()=>{
 assert.equal(locations.validateLocationRegistry(registry),registry);
 assert.equal(registry.locations.length,8);
 assert.equal(registry.default_location_id,'ferry-beach-saco');
 const camp=registry.locations.find(item=>item.id==='camp-ellis');
 assert.equal(camp.reference.latitude,null);
 assert.equal(camp.reference.longitude,null);
 assert.throws(()=>locations.validateLocationRegistry({...registry,default_location_id:'missing'}),/Default location/);
 assert.throws(()=>locations.validateLocationRegistry({...registry,locations:[...registry.locations,{...profile,id:'ferry-beach-saco'}]}),/duplicate id/);
});

test('location preference accepts only registry ids and persists locally',()=>{
 assert.equal(locations.readSelectedLocation(registry),'ferry-beach-saco');
 locationContext.localStorage.value='pine-point';
 assert.equal(locations.readSelectedLocation(registry),'pine-point');
 locationContext.localStorage.value='private-address';
 assert.equal(locations.readSelectedLocation(registry),'ferry-beach-saco');
 locations.saveSelectedLocation('oob-central');
 assert.equal(locationContext.localStorage.value,'oob-central');
});

test('marine parser preserves native periods and only parses the verified ANZ154 section',()=>{
 const parsed=marine.marineForecastSection(sampleText);
 assert.equal(parsed.zone_id,'ANZ154');
 assert.equal(parsed.periods.length,3);
 assert.equal(parsed.periods[0].native_interval_label,'TONIGHT');
 assert.match(parsed.periods[0].wind,/NE winds/);
 assert.match(parsed.periods[0].seas,/Seas 1 foot/);
 assert.match(parsed.periods[0].wave_detail,/Wave Detail: NE 2 ft/);
 assert.match(parsed.original_text,/SMALL CRAFT ADVISORY/);
 assert.equal(marine.marineForecastSection(sampleText.replace('ANZ154','ANZ999')) ,null);
});

test('marine validation rejects wrong identity, HTML, missing zone and future issuance',()=>{
 const base={productCode:'CWF',issuingOffice:'KGYX',issuanceTime:'2026-12-11T10:00:00Z',id:'sample',productText:sampleText};
 const at=Date.parse('2026-12-11T12:00:00Z');
 assert.equal(marine.validateMarineForecastPayload(base,profile,at).status,'available');
 assert.equal(marine.validateMarineForecastPayload({...base,productText:'<!doctype html><html></html>'},profile,at).status,'unavailable');
 assert.match(marine.validateMarineForecastPayload({...base,issuingOffice:'KBOX'},profile,at).reason,/identity/);
 assert.match(marine.validateMarineForecastPayload({...base,issuanceTime:'2026-12-11T13:00:00Z'},profile,at).reason,/future/);
 const camp=registry.locations.find(item=>item.id==='camp-ellis');
 assert.match(marine.validateMarineForecastPayload(base,camp,at).reason,/applicable/);
});

test('stale official marine products remain labelled stale and retain original text fallback',()=>{
 const result=marine.validateMarineForecastPayload({productCode:'CWF',issuingOffice:'KGYX',issuanceTime:'2026-12-10T00:00:00Z',productText:sampleText},profile,Date.parse('2026-12-11T12:00:00Z'));
 assert.equal(result.status,'stale');
 assert.match(result.original_text,/Coastal Waters from Cape Elizabeth/);
 assert.equal(result.periods[1].native_interval_label,'FRI');
});
