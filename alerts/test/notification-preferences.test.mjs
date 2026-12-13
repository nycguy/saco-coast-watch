import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { isWithinQuietHours, normalizeNotificationPreferences, notificationSuppression } from '../src/notification-preferences.mjs';
import { enqueuePushTransition, sendThresholdPush } from '../src/push-delivery.mjs';
import { validSubscription } from './fixtures.mjs';
import { handlePushApi } from '../src/push-http.mjs';
import { getDevicePreferences, registerDevice, setDevicePreferences } from '../src/push-device-store.mjs';
import { fetchCoastalAlertSnapshot } from '../src/coastal-push-events.mjs';

const ID = '11111111-1111-4111-8111-111111111111';
const quiet = { starts: true, ends: true, changes: true, sound: true, quietHours: { enabled: true, start: '22:00', end: '07:00', timezone: 'America/New_York' }, criticalHazardOverride: true };

test('legacy selector payloads receive safe, backward-compatible defaults', () => {
  const normalized = normalizeNotificationPreferences({ starts: false });
  assert.deepEqual(normalized.quietHours, { enabled: false, start: '22:00', end: '07:00', timezone: 'America/New_York' });
  assert.equal(normalized.criticalHazardOverride, true);
  assert.deepEqual(normalizeNotificationPreferences({ quietHoursEnabled: true, quietHoursStart: '21:30', quietHoursEnd: '06:15', quietHoursTimezone: 'America/New_York', criticalOverride: false }).quietHours, { enabled: true, start: '21:30', end: '06:15', timezone: 'America/New_York' });
  assert.equal(normalizeNotificationPreferences({ criticalHazardsOverrideQuietHours: false }).criticalHazardOverride, false);
  assert.equal(normalizeNotificationPreferences({ quietHours: { enabled: true, start: '21:30', end: '06:15', timezone: 'America/Chicago' } }), null);
  assert.equal(normalizeNotificationPreferences({ quietHours: { enabled: true, start: '9:00', end: '06:15', timezone: 'America/New_York' } }), null);
});

test('quiet hours use America/New_York wall time across DST transitions', () => {
  // Spring-forward: 01:30 EST and 03:30 EDT are both before the 07:00 end.
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-03-08T06:30:00Z') / 1000), true);
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-03-08T07:30:00Z') / 1000), true);
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-03-08T11:00:00Z') / 1000), false);
  // Fall-back: the repeated 01:30 remains inside the same local interval.
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-11-01T05:30:00Z') / 1000), true);
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-11-01T06:30:00Z') / 1000), true);
  assert.equal(isWithinQuietHours(quiet, Date.parse('2026-11-01T12:00:00Z') / 1000), false);
});

test('critical hazard override bypasses quiet hours only when enabled', () => {
  assert.equal(notificationSuppression(quiet, { epochSeconds: Date.parse('2026-01-15T03:00:00Z') / 1000 }).suppressed, true);
  assert.equal(notificationSuppression(quiet, { epochSeconds: Date.parse('2026-01-15T03:00:00Z') / 1000, criticalHazard: true }).suppressed, false);
  assert.equal(notificationSuppression({ ...quiet, criticalHazardOverride: false }, { epochSeconds: Date.parse('2026-01-15T03:00:00Z') / 1000, criticalHazard: true }).suppressed, true);
  assert.equal(notificationSuppression({ ...quiet, quietHours: { ...quiet.quietHours, start: '00:00', end: '00:00' } }, { epochSeconds: Date.parse('2026-01-15T12:00:00Z') / 1000 }).suppressed, true);
});

test('official extreme or immediate events carry an explicit critical-hazard bit', async () => {
  const now = Date.parse('2026-01-15T12:00:00Z');
  const result = await fetchCoastalAlertSnapshot(async () => new Response(JSON.stringify({ type: 'FeatureCollection', features: [{ properties: { id: 'urn:critical', event: 'Coastal Flood Warning', headline: 'Immediate coastal warning', severity: 'Severe', urgency: 'Immediate' } }] }), { headers: { Date: 'Thu, 15 Jan 2026 12:00:00 GMT' } }), now);
  assert.equal([...result.events.values()][0].criticalHazard, true);
});

function queueDb(device, queue = []) {
  const calls = [];
  return { calls, prepare(sql) {
    const call = { sql, args: [] }; calls.push(call);
    return { bind(...args) { call.args = args; return this; }, async all() { return { results: sql.includes('push_devices WHERE enabled=1') ? [device] : queue }; }, async run() { return { meta: { changes: 1 } }; } };
  } };
}

test('event enqueue suppresses quiet-hours delivery but preserves critical hazards', async () => {
  const event = { eventKey: 'urn:test:quiet', fingerprint: 'a'.repeat(64), kind: 'start', title: 'Coastal alert', body: 'Official update', url: 'https://nycguy.github.io/saco-coast-watch/' };
  const quietDb = queueDb({ id: ID, event_prefs_json: JSON.stringify(quiet) });
  await enqueuePushTransition(quietDb, event, Date.parse('2026-01-15T03:00:00Z') / 1000);
  assert.equal(quietDb.calls.length, 1);
  const criticalDb = queueDb({ id: ID, event_prefs_json: JSON.stringify(quiet) });
  await enqueuePushTransition(criticalDb, { ...event, criticalHazard: true }, Date.parse('2026-01-15T03:00:00Z') / 1000);
  assert.equal(criticalDb.calls.length, 2);
  assert.equal(JSON.parse(criticalDb.calls[1].args[5]).criticalHazard, true);
});

test('threshold transport suppresses in quiet hours before touching the provider', async () => {
  const previous = globalThis.fetch;
  let providerCalls = 0;
  globalThis.fetch = async () => { providerCalls++; throw new Error('provider must not be called'); };
  try {
    const result = await sendThresholdPush({ DB: queueDb({}), VAPID_PUBLIC_KEY: 'unused', VAPID_PRIVATE_KEY: 'unused', SUPPORT_EMAIL: 'alerts@example.org' }, {
      id: ID, endpoint: validSubscription.endpoint, p256dh: validSubscription.keys.p256dh, auth: validSubscription.keys.auth,
      event_prefs_json: JSON.stringify(quiet),
    }, { metric: 'waterObserved', title: 'Threshold', body: '12 ft', url: 'https://nycguy.github.io/saco-coast-watch/' }, Date.parse('2026-01-15T03:00:00Z') / 1000);
    assert.deepEqual(result, { sent: false, expired: false, suppressed: true, reason: 'quiet_hours' });
    assert.equal(providerCalls, 0);
  } finally { globalThis.fetch = previous; }
});

test('API persists and reads back the typed quiet-hours contract under device ownership', async () => {
  const deviceId = ID;
  const token = 'a'.repeat(64);
  const stored = { event_prefs_json: JSON.stringify({ starts: true, ends: true, changes: true, sound: true }) };
  const calls = [];
  const DB = { prepare(sql) {
    const call = { sql, args: [] }; calls.push(call);
    return { bind(...args) { call.args = args; return this; }, async first() {
      if (sql.includes('SELECT event_prefs_json')) return stored;
      return null;
    }, async run() {
      if (sql.startsWith('UPDATE push_devices SET event_prefs_json')) {
        stored.event_prefs_json = call.args[0];
        stored.quiet_hours_enabled = call.args[1];
        stored.quiet_hours_start = call.args[2];
        stored.quiet_hours_end = call.args[3];
        stored.quiet_hours_timezone = call.args[4];
        stored.critical_hazard_override = call.args[5];
      }
      return { meta: { changes: 1 } };
    } };
  } };
  const env = { DB, ALLOWED_ORIGIN: 'https://nycguy.github.io', PUSH_API_ENABLED: 'true', TOKEN_SECRET: 's'.repeat(32) };
  const preferences = { starts: true, ends: false, changes: true, quietHours: { enabled: true, start: '21:30', end: '06:45', timezone: 'America/New_York' }, criticalHazardOverride: false };
  const update = new Request('https://worker.example.test/push/devices/preferences', { method: 'PUT', headers: { Origin: env.ALLOWED_ORIGIN, 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }, body: JSON.stringify({ deviceId, preferences }) });
  const updateResponse = await handlePushApi(update, env);
  assert.equal(updateResponse.status, 200);
  assert.deepEqual((await updateResponse.json()).preferences, { starts: true, ends: false, changes: true, sound: true, quietHours: preferences.quietHours, criticalHazardOverride: false });
  const read = new Request(`https://worker.example.test/push/devices/preferences?deviceId=${deviceId}`, { headers: { Origin: env.ALLOWED_ORIGIN, Authorization: `Bearer ${token}` } });
  const readResponse = await handlePushApi(read, env);
  assert.equal(readResponse.status, 200);
  assert.deepEqual((await readResponse.json()).preferences, { starts: true, ends: false, changes: true, sound: true, quietHours: preferences.quietHours, criticalHazardOverride: false });
  assert.match(calls.find(call => call.sql.startsWith('UPDATE push_devices SET')).sql, /quiet_hours_timezone/);
});

test('legacy pre-0007 schema keeps the JSON contract usable until the additive migration is applied', async () => {
  const calls = [];
  const DB = { prepare(sql) {
    calls.push(sql);
    return { bind(...args) { this.args = args; return this; }, async first() {
      if (sql.includes('quiet_hours_enabled')) throw new Error('no such column: quiet_hours_enabled');
      return { event_prefs_json: JSON.stringify({ starts: true, ends: true, changes: true, quietHours: quiet.quietHours }) };
    }, async run() {
      if (sql.includes('quiet_hours_enabled')) throw new Error('no such column: quiet_hours_enabled');
      return { meta: { changes: 1 } };
    } };
  } };
  const saved = await registerDevice(DB, validSubscription, quiet, 100, { id: ID, tokenHash: 'c'.repeat(64) });
  assert.equal(saved.id, ID);
  assert.equal(await setDevicePreferences(DB, ID, 'c'.repeat(64), quiet, 101), true);
  assert.equal((await getDevicePreferences(DB, ID, 'c'.repeat(64))).quietHours.enabled, true);
  assert.ok(calls.some(sql => sql.startsWith('INSERT INTO push_devices(id,endpoint,p256dh,auth,token_hash,event_prefs_json,enabled')));
  assert.ok(calls.some(sql => sql.startsWith('UPDATE push_devices SET event_prefs_json=?,updated_at')));
});

test('queued event remains retryable during quiet hours and is not sent to the provider', async () => {
  const row = { id: 'b'.repeat(64), device_id: ID, payload_json: JSON.stringify({ application: 'SacoCast', kind: 'start', criticalHazard: false }), transition_kind: 'start', event_prefs_json: JSON.stringify(quiet), endpoint: validSubscription.endpoint, p256dh: validSubscription.keys.p256dh, auth: validSubscription.keys.auth, attempts: 0 };
  const DB = queueDb({ id: ID, event_prefs_json: JSON.stringify(quiet) }, [row]);
  const previous = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error('provider must not be called'); };
  try {
    const { deliverQueuedPush } = await import('../src/push-delivery.mjs');
    const result = await deliverQueuedPush({ DB, PUSH_EVENTS_ENABLED: 'true', VAPID_PUBLIC_KEY: 'public', VAPID_PRIVATE_KEY: 'private', SUPPORT_EMAIL: 'alerts@example.org' }, Date.parse('2026-01-15T03:00:00Z') / 1000);
    assert.deepEqual(result, { pushAttempted: 0, pushSent: 0, pushExpired: 0, pushDeferred: false });
    const reschedule = DB.calls.find(call => call.sql.includes("last_error='quiet hours'"));
    assert.equal(reschedule.args[0], Date.parse('2026-01-15T03:00:00Z') / 1000 + 300);
  } finally { globalThis.fetch = previous; }
});

test('0007 is additive and its explicit rollback boundary does not delete legacy data', () => {
  const migration = readFileSync(new URL('../migrations/0007_notification_preferences.sql', import.meta.url), 'utf8');
  assert.match(migration, /ALTER TABLE push_devices ADD COLUMN quiet_hours_enabled/);
  assert.match(migration, /quiet_hours_timezone TEXT NOT NULL DEFAULT 'America\/New_York'/);
  assert.match(migration, /critical_hazard_override INTEGER NOT NULL DEFAULT 1/);
  assert.match(migration, /CREATE INDEX IF NOT EXISTS push_devices_quiet_hours_idx/);
  assert.doesNotMatch(migration, /\b(?:DROP|DELETE|TRUNCATE|UPDATE)\b\s+(?:TABLE\s+)?(?:subscribers|push_devices|alert_state|push_subscriptions)\b/i);
});
