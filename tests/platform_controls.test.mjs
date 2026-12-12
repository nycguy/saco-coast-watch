import test from 'node:test';
import assert from 'node:assert/strict';
import { cameraFreshness, isQuietHours, normalizeNotificationPreferences, normalizePreferences, notificationEventStatus, permissionState, resourceStatus, safeDeepLink, suppressDuplicate } from '../platform/controls.mjs';

test('preferences normalize locally with safe category defaults', () => {
  const result = normalizePreferences({ enabled: true, quietStart: 'bad', categories: { cameras: true }, sound: false });
  assert.deepEqual(result, { enabled: true, quietStart: '22:00', quietEnd: '07:00', sound: false, categories: { waterLevel: true, waves: true, cameras: true }, cameraFreshness: true });
});

test('quiet hours handle overnight and same-time windows', () => {
  assert.equal(isQuietHours('23:30', '22:00', '07:00'), true);
  assert.equal(isQuietHours('12:00', '22:00', '07:00'), false);
  assert.equal(isQuietHours('12:00', '12:00', '12:00'), true);
});

test('duplicate suppression is key and time-window bounded', () => {
  const history = [{ key: 'wave:high', at: '2026-12-11T12:00:00Z' }];
  assert.equal(suppressDuplicate({ key: 'wave:high', at: '2026-12-11T12:20:00Z' }, history), true);
  assert.equal(suppressDuplicate({ key: 'wave:high', at: '2026-12-11T12:31:00Z' }, history), false);
  assert.equal(suppressDuplicate({ key: 'water:high', at: '2026-12-11T12:20:00Z' }, history), false);
});

test('camera freshness distinguishes unavailable, fresh and stale', () => {
  const now = Date.parse('2026-12-11T12:20:00Z');
  assert.equal(cameraFreshness({ status: 'link_only' }, now).status, 'unavailable');
  assert.equal(cameraFreshness({ status: 'available', captured_at: '2026-12-11T12:10:00Z' }, now).status, 'fresh');
  assert.equal(cameraFreshness({ status: 'available', captured_at: '2026-12-11T11:00:00Z' }, now).status, 'stale');
});

test('resource status reports immutable dataset budget without network fanout', () => {
  const result = resourceStatus({ datasets: { a: { bytes: 10 }, b: { bytes: 20 } } }, 25);
  assert.deepEqual(result, { dataset_count: 2, total_bytes: 30, largest_bytes: 20, within_dataset_budget: true });
});

test('notification preferences are conservative and location-scoped', () => {
  const result = normalizeNotificationPreferences({
    enabled: true,
    locations: ['ferry-beach-saco', 'private-address'],
    categories: ['official_alert', 'research_only'],
    minimumSeverity: 'invalid',
    leadTimesMinutes: [60, 999],
    quietHours: { start: 'bad', timezone: 'not/a-zone' },
  }, ['ferry-beach-saco', 'camp-ellis']);
  assert.deepEqual(result, {
    enabled: true,
    locations: ['ferry-beach-saco'],
    categories: ['official_alert'],
    minimumSeverity: 'moderate',
    leadTimesMinutes: [60],
    quietHours: { enabled: true, start: '22:00', end: '07:00', timezone: 'America/New_York' },
    criticalHazardsOverrideQuietHours: false,
    sound: true,
  });
});

test('permission state never treats a missing worker as granted', () => {
  assert.equal(permissionState({ permission: 'granted', hasServiceWorker: false }).state, 'unsupported');
  assert.equal(permissionState({ permission: 'default', hasServiceWorker: true }).state, 'not_requested');
  assert.equal(permissionState({ permission: 'denied', hasServiceWorker: true }).state, 'denied');
});

test('deep links stay inside the application scope', () => {
  assert.equal(safeDeepLink('?view=outlook', 'https://example.test/app/').href, 'https://example.test/app/?view=outlook');
  assert.equal(safeDeepLink('https://evil.test/', 'https://example.test/app/'), null);
  assert.equal(safeDeepLink('javascript:alert(1)', 'https://example.test/app/'), null);
});

test('notification event gate fails closed for research and stale inputs', () => {
  const base = { location_id: 'ferry-beach-saco', source_role: 'official_alert', severity: 'moderate', issued_at: '2026-12-12T10:00:00Z', valid_from: '2026-12-12T11:00:00Z', quality: { state: 'qualified', stale: false } };
  assert.equal(notificationEventStatus(base).state, 'eligible');
  assert.equal(notificationEventStatus({ ...base, source_role: 'research_only' }).state, 'unavailable');
  assert.equal(notificationEventStatus({ ...base, quality: { state: 'qualified', stale: true } }).state, 'unavailable');
});
