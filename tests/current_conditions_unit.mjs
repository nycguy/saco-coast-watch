import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source=fs.readFileSync(new URL('../js/current-conditions.js',import.meta.url),'utf8');
const context={window:{},now:()=>Date.parse('2026-12-11T12:00:00Z')};
vm.runInNewContext(source,context);

test('current-condition formatting preserves unavailable observations instead of treating them as zero',()=>{
 assert.equal(context.window.SacoCurrentConditions.currentConditionValue(null,' ft MLLW'),'Unavailable');
 assert.equal(context.window.SacoCurrentConditions.currentConditionValue(undefined,' ft MLLW'),'Unavailable');
 assert.equal(context.window.SacoCurrentConditions.currentConditionValue(0,' mph'),'0.0 mph');
 assert.equal(context.window.SacoCurrentConditions.currentConditionValue(4.56,' ft'),'4.56 ft');
});

test('offshore buoy freshness is measurement-specific and rejects stale snapshots',()=>{
 const fresh=Date.parse('2026-12-11T11:45:00Z');
 const state={marineSnapshotAt:Date.parse('2026-12-11T11:50:00Z'),marine:{'44007':{wave_observed_at:new Date(fresh).toISOString(),wave_height_ft:4.2}}};
 context.state=state;vm.runInNewContext('result=currentMarineSnapshot()',context);
 assert.equal(context.result.fresh,true);
 state.marine['44007'].wave_observed_at='2026-12-11T10:00:00Z';
 vm.runInNewContext('result=currentMarineSnapshot()',context);
 assert.equal(context.result.fresh,false);
});
