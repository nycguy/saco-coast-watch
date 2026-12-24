import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const source=readFileSync(new URL('../js/data.js',import.meta.url),'utf8');
const context=vm.createContext({Date});
vm.runInContext(source,context);
const stamp=new Date().toISOString();
const observation=(speed,gust,unitCode)=>({properties:{timestamp:stamp,windSpeed:{value:speed,unitCode},windGust:{value:gust,unitCode},temperature:{value:13,unitCode:'wmoUnit:degC'},windDirection:{value:160}}});

test('KPWM regression: NWS km/h must convert to mph exactly once',()=>{
 const result=vm.runInContext('observationFromNWS',context)(observation(38.892,57.412,'wmoUnit:km_h-1'),'KPWM');
 assert.ok(Math.abs(result.wind-24.166)<0.05);
 assert.ok(Math.abs(result.gust-35.674)<0.05);
 assert.equal(result.station,'KPWM');
});
test('NWS m/s, knots, mph and unknown units',()=>{
 const convert=vm.runInContext('observationWindMph',context);
 assert.ok(Math.abs(convert({value:10,unitCode:'wmoUnit:m_s-1'})-22.36936)<0.001);
 assert.ok(Math.abs(convert({value:21,unitCode:'wmoUnit:kn'})-24.16637)<0.001);
 assert.equal(convert({value:24,unitCode:'wmoUnit:mi_h-1'}),24);
 assert.equal(convert({value:10,unitCode:'unknown'}),null);
 assert.equal(convert({value:null,unitCode:'wmoUnit:km_h-1'}),null);
 assert.equal(convert({value:-5,unitCode:'wmoUnit:km_h-1'}),null);
});

test('forecast object wind speed and gust share explicit unit normalization',()=>{
 const parse=vm.runInContext('parseWindSpeed',context);
 const forecast=vm.runInContext('forecastPeriod',context);
 assert.ok(Math.abs(parse({value:36,unitCode:'wmoUnit:km_h-1'})-22.36936)<0.001);
 assert.ok(Math.abs(parse({value:10,unitCode:'wmoUnit:m_s-1'})-22.36936)<0.001);
 assert.equal(parse({value:10,unitCode:'unknown'}),null);
 const p=forecast({startTime:'2026-12-24T15:00:00Z',endTime:'2026-12-24T16:00:00Z',windSpeed:'15 to 20 mph',windGust:{value:36,unitCode:'wmoUnit:km_h-1'}});
 assert.equal(p.wind,20);
 assert.ok(Math.abs(p.gust-22.36936)<0.001);
 assert.equal(forecast({...{startTime:'2026-12-24T15:00:00Z',endTime:'2026-12-24T16:00:00Z'},windGust:{value:36,unitCode:'unknown'}}).gust,null);
});
