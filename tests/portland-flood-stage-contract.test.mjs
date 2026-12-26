import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

// Independently asserted Portland NOAA gauge flood stages in feet MLLW.
const source=readFileSync(new URL('../js/config.js',import.meta.url),'utf8');
const context=vm.createContext({});
vm.runInContext(source,context);
const stages=Array.from(vm.runInContext('THRESHOLDS',context),s=>({name:s.name,value:s.value}));
const classify=value=>{
 if(typeof value!=='number'||!Number.isFinite(value))return 'Unavailable';
 return [...stages].reverse().find(s=>value>=s.value)?.name||'Below Minor';
};

test('Portland flood stages are exactly 12/13/14 ft MLLW in ascending order',()=>{
 assert.deepEqual(stages,[{name:'Minor',value:12},{name:'Moderate',value:13},{name:'Major',value:14}]);
});

test('Portland flood stage exact boundaries and near-boundary values',()=>{
 for(const [level,expected] of [[11.99,'Below Minor'],[12,'Minor'],[12.99,'Minor'],[13,'Moderate'],[13.99,'Moderate'],[14,'Major'],[14.01,'Major'],[0,'Below Minor'],[-1,'Below Minor']]){
  assert.equal(classify(level),expected,String(level));
 }
});

test('Portland flood stage cannot be inferred from missing or malformed readings',()=>{
 for(const value of [null,undefined,NaN,Infinity,-Infinity,'','13',{}])assert.equal(classify(value),'Unavailable');
});
