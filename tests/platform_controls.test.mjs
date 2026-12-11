import test from 'node:test';
import assert from 'node:assert/strict';
import { cameraFreshness, isQuietHours, normalizePreferences, resourceStatus, suppressDuplicate } from '../platform/controls.mjs';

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
