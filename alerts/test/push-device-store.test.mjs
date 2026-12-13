const deviceId = '11111111-1111-4111-8111-111111111111';
const credentialHash = 'c'.repeat(64);
import test from 'node:test';
import assert from 'node:assert/strict';
import { registerDevice, setDevicePreferences, getDevicePreferences, disableDevice, getDeviceThresholdPreferences, setDeviceThresholdPreferences } from '../src/push-device-store.mjs';
import { validSubscription } from './fixtures.mjs';
const subscription = { ...validSubscription, endpoint: 'https://web.push.apple.com/device' };
function mockDb(existing = null, changes = 1) {
  const calls = [];
  return { calls, prepare(sql) { const call = { sql, args: [] }; calls.push(call); return { bind(...args) { call.args = args; return this; }, async first() { return existing; }, async run() { return { meta: { changes } }; } }; } };
}
test('new browser subscription is stored without an email subscriber record', async () => {
  const db = mockDb();
  const result = await registerDevice(db, subscription, null, 100, { id: deviceId, tokenHash: credentialHash });
  assert.equal(result.id, deviceId);
  assert.equal(result.preferences.quietHours.timezone, 'America/New_York');
  assert.equal(result.preferences.criticalHazardOverride, true);
  assert.match(db.calls[0].sql, /^INSERT INTO push_devices/);
  assert.equal(db.calls[0].args[5], JSON.stringify(result.preferences));
});
test('duplicate endpoint does not replace existing ownership token', async () => {
  const db = mockDb(null, 0);
  assert.deepEqual(await registerDevice(db, subscription, null, 100, { id: deviceId, tokenHash: credentialHash }), { conflict: true });
  assert.equal(db.calls.length, 1);
});
test('invalid subscriptions never touch database', async () => {
  const db = mockDb();
  assert.equal(await registerDevice(db, { ...subscription, endpoint: 'http://example.com' }, null, 100, { id: deviceId, tokenHash: credentialHash }), null);
  assert.equal(db.calls.length, 0);
});
test('preference changes and disabling require matching credential hash', async () => {
  const db = mockDb(null, 1);
  assert.equal(await setDevicePreferences(db, deviceId, credentialHash, { ends: false }, 101), true);
  assert.equal(await disableDevice(db, deviceId, credentialHash, 102), true);
  assert.match(db.calls[0].sql, /WHERE id=\? AND token_hash=\?/);
  assert.match(db.calls[1].sql, /DELETE FROM push_devices WHERE id=\? AND token_hash=\?/);
  assert.equal(await disableDevice(mockDb(null, 0), deviceId, 'd'.repeat(64), 102), false);
});
test('reading preferences requires the owner token and returns stored choices', async()=>{
  const prefs={starts:false,ends:true,changes:false};
  const db=mockDb({event_prefs_json:JSON.stringify(prefs)});
  assert.deepEqual(await getDevicePreferences(db,deviceId,credentialHash),{...prefs,sound:true,quietHours:{enabled:false,start:'22:00',end:'07:00',timezone:'America/New_York'},criticalHazardOverride:true});
  assert.match(db.calls[0].sql,/WHERE id=\? AND token_hash=\? AND enabled=1/);
  assert.equal(await getDevicePreferences(mockDb(null),deviceId,credentialHash),null);
});

test('invalid device credentials are rejected before database access', async () => {
  const db = mockDb();
  assert.equal(await registerDevice(db, subscription, null, 100, { id: 'invalid', tokenHash: credentialHash }), null);
  assert.equal(await setDevicePreferences(db, deviceId, 'invalid', {}, 100), false);
  assert.equal(await disableDevice(db, 'invalid', credentialHash, 100), false);
  assert.equal(db.calls.length, 0);
});

test('an endpoint conflict cannot overwrite the prior device', async () => {
  const db = mockDb(null, 0);
  const result = await registerDevice(db, subscription, { starts: false }, 103, { id: deviceId, tokenHash: credentialHash });
  assert.deepEqual(result, { conflict: true });
  assert.equal(db.calls.length, 1);
  assert.match(db.calls[0].sql, /ON CONFLICT\(endpoint\) DO NOTHING/);
});

test('an unsuccessful insert is not reported as enrolled', async () => {
  const db = mockDb(null, 0);
  const result = await registerDevice(db, subscription, null, 104, { id: deviceId, tokenHash: credentialHash });
  assert.notEqual(result?.id, deviceId);
});


test('threshold preferences are owned by the same device credential and default safely', async () => {
  const prefs={metrics:{
    waterObserved:{enabled:false,threshold:12},waterForecast:{enabled:false,threshold:12},wind:{enabled:false,threshold:30},
    gust:{enabled:false,threshold:45},tempHigh:{enabled:true,threshold:85},tempLow:{enabled:false,threshold:32}
  },channels:{push:true,email:false}};
  const calls=[];
  const db={
    prepare(sql){const call={sql,args:[]};calls.push(call);return{
      bind(...args){call.args=args;return this;},
      async first(){
        if(sql.startsWith('SELECT id FROM push_devices')) return {id:deviceId};
        if(sql.startsWith('SELECT linked_subscriber_id')) return null;
        if(sql.includes('LEFT JOIN push_threshold_preferences')) return {prefs_json:null,linked_subscriber_id:null,email:null};
        return null;
      },
      async run(){return {meta:{changes:1}};}
    };}
  };
  const saved=await setDeviceThresholdPreferences(db,deviceId,credentialHash,prefs,200);
  assert.equal(saved.preferences.metrics.tempHigh.threshold,85);
  const loaded=await getDeviceThresholdPreferences(db,deviceId,credentialHash);
  assert.equal(loaded.preferences.channels.push,false);
  assert.equal(loaded.preferences.metrics.tempHigh.threshold,90);
});
