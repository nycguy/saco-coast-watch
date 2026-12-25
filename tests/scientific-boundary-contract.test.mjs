import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

// Fixed-clock, source-to-UI numerical contracts. These tests run in the existing CI Node suite.
const source=readFileSync(new URL('../js/data.js',import.meta.url),'utf8');
const fixedNow=Date.parse('2026-12-24T20:00:00Z');
class FixedDate extends Date {constructor(...args){super(...(args.length?args:[fixedNow]));} static now(){return fixedNow;}}
const context=vm.createContext({Date:FixedDate});
vm.runInContext(source,context);
const call=name=>vm.runInContext(name,context);
const reading=(timestamp,unitCode='wmoUnit:km_h-1',value=36)=>({properties:{timestamp,windSpeed:{value,unitCode},windGust:{value:54,unitCode},temperature:{value:0,unitCode:'wmoUnit:degC'}}});

test('NWS station rejects stale and future observations rather than displaying live wind',()=>{
 const parse=call('observationFromNWS');
 assert.throws(()=>parse(reading('2026-12-24T17:59:59Z'),'KPWM'),/older than 2 hours/);
 assert.throws(()=>parse(reading('2026-12-24T20:10:01Z'),'KPWM'),/future-dated/);
 assert.ok(Math.abs(parse(reading('2026-12-24T18:00:00Z'),'KPWM').wind-22.36936)<0.001);
 assert.ok(Math.abs(parse(reading('2026-12-24T20:10:00Z'),'KPWM').gust-33.55404)<0.001);
});

test('invalid units cannot create apparently valid wind observations',()=>{
 const parse=call('observationFromNWS');
 for(const unit of ['unknown','', 'wmoUnit:degC']){
  const result=parse(reading('2026-12-24T19:00:00Z',unit),'KPWM');
  assert.equal(result.wind,null);
  assert.equal(result.gust,null);
 }
});

test('astronomical series drops invalid and future observations and preserves valid zero',()=>{
 const decode=call('decodeObservations');
 const points=decode({data:[
  {t:'2026-12-24 19:00',v:'0'},
  {t:'2026-12-24 20:11',v:'13'},
  {t:'2026-12-24 19:10',v:'not-a-number'},
  {t:'2026-12-24 19:30',v:'12.0'},
 ]});
 assert.deepEqual(Array.from(points,p=>p.v),[0,12]);
});

test('peak calculations obey fixed windows and exact boundary values',()=>{
 const peak=call('peak');
 const hours=h=>fixedNow+h*3600000;
 const points=[{t:hours(-1),v:14.5},{t:hours(0),v:12},{t:hours(24),v:13},{t:hours(24.01),v:14},{t:hours(72),v:12.5},{t:hours(72.01),v:16}];
 assert.equal(peak(points,hours(0),hours(24)).v,13);
 assert.equal(peak(points,hours(0),hours(72)).v,14);
 assert.equal(peak(points,hours(0),hours(0)).v,12);
 assert.equal(peak(points,hours(73),hours(74)),null);
});

test('forecast rejects malformed periods and converts Celsius without inventing missing gusts',()=>{
 const forecast=call('forecastPeriod');
 const base={startTime:'2026-12-24T20:00:00Z',endTime:'2026-12-24T21:00:00Z',temperature:0,temperatureUnit:'C',windSpeed:'15 to 20 mph'};
 assert.equal(forecast({...base,endTime:base.startTime}),null);
 assert.equal(forecast({...base,startTime:'bad'}),null);
 const p=forecast(base);
 assert.equal(p.temp,32);
 assert.equal(p.wind,20);
 assert.equal(p.gust,null);
});

test('final weather display rejects stale, malformed and out-of-range values',()=>{
 const display=call('weatherObservationDisplay');
 const t=fixedNow-30*60000;
 assert.equal(display({t:fixedNow-2*3600000-1,wind:24}).fresh,false);
 assert.equal(display({t:fixedNow+11*60000,wind:24}).fresh,false);
 assert.equal(display({t,wind:87,gust:128,temp:40,humidity:60,direction:160}).wind,87);
 const bad=display({t,wind:Infinity,gust:-1,temp:999,humidity:101,direction:361});
 assert.equal(bad.fresh,false);
 assert.equal(bad.wind,null);
 const zero=display({t,wind:0,gust:0,temp:0,humidity:0,direction:0});
 assert.equal(zero.fresh,true);
 assert.equal(zero.wind,0);
 assert.equal(zero.gust,0);
 assert.equal(zero.temp,0);
});

test('station temperature respects explicit Celsius, Fahrenheit and Kelvin units',()=>{
 const convert=call('observationTemperatureF');
 assert.equal(convert({value:0,unitCode:'wmoUnit:degC'}),32);
 assert.equal(convert({value:50,unitCode:'wmoUnit:degF'}),50);
 assert.ok(Math.abs(convert({value:273.15,unitCode:'wmoUnit:K'})-32)<0.00001);
 for(const unit of ['', 'unknown', 'wmoUnit:km_h-1'])assert.equal(convert({value:20,unitCode:unit}),null);
 assert.equal(convert({value:null,unitCode:'wmoUnit:degC'}),null);
 const parse=call('observationFromNWS');
 const obs=reading('2026-12-24T19:00:00Z');
 obs.properties.temperature={value:50,unitCode:'wmoUnit:degF'};
 assert.equal(parse(obs,'KPWM').temp,50);
 obs.properties.temperature={value:20,unitCode:'unknown'};
 assert.equal(parse(obs,'KPWM').temp,null);
});
