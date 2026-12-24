import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const source=readFileSync(new URL('../js/hazards.js',import.meta.url),'utf8');
const ctx=vm.createContext({});vm.runInContext(source,ctx);
const fmt=vm.runInContext('fmtHaz',ctx);
test('missing hazard measurements are not rendered as zero',()=>{
 for(const v of [null,undefined,'',NaN,{},false])assert.equal(fmt(v,0,' mph'),'--');
 assert.equal(fmt(0,0,' mph'),'0 mph');
 assert.equal(fmt(12.05,2,' ft'),'12.05 ft');
 assert.equal(fmt(-2,0,'°F'),'-2°F');
});
