import test from 'node:test';
import assert from 'node:assert/strict';
import {
  PORTLAND_THRESHOLDS,
  classifyEpisode,
  contiguousSegments,
  featureStatus,
  normalizeHistoricalEvents,
  separateSeries,
  sourceState,
  thresholdScope,
} from '../ux-004/data-contract.mjs';

test('water levels and wave heights remain separate physical variables', () => {
  const separated = separateSeries({ water: [{ observed_at: '2026-01-01T00:00:00Z', v: 12 }], waves: [{ valid_at: '2026-01-01T00:00:00Z', value: 3 }] });
  assert.equal(separated.water[0].variable, 'water_level');
  assert.equal(separated.water[0].datum, 'MLLW');
  assert.equal(separated.waves[0].variable, 'wave_height');
  assert.equal(separated.waves[0].datum, 'not_applicable');
  assert.notEqual(separated.water[0].value, separated.waves[0].value);
});

test('Portland thresholds are scoped to Portland MLLW only', () => {
  assert.deepEqual(thresholdScope('8418150', 'MLLW'), PORTLAND_THRESHOLDS);
  assert.equal(thresholdScope('432742070225401', 'NAVD88'), null);
  assert.equal(thresholdScope('8418150', 'NAVD88'), null);
});

test('episode category is distinct from maximum observed severity', () => {
  assert.deepEqual(classifyEpisode({ severity: 'minor', peak_ft_mllw: 14.549 }), { category: 'minor', maximumSeverity: 'major', categoryIsMaximum: false });
  const events = normalizeHistoricalEvents({ episodes: [{ event_id: 'e1', event_name: 'Event', severity: 'minor', peak_ft_mllw: 14.549 }, { event_id: 'e1', event_name: 'Event', severity: 'moderate', peak_ft_mllw: 14.549 }] });
  assert.equal(events[0].maxSeverity, 'major');
  assert.deepEqual(events[0].episodes.map(item => item.severity), ['minor', 'moderate']);
});

test('gaps become visible segments instead of interpolated values', () => {
  const rows = [{ value: 1 }, { value: 2 }, { value: null }, { value: 4 }, { value: 5 }, { value: 'bad' }];
  assert.deepEqual(contiguousSegments(rows), [[rows[0], rows[1]], [rows[3], rows[4]]]);
});

test('source state exposes stale, unavailable and malformed states', () => {
  const now = Date.parse('2026-12-12T12:00:00Z');
  assert.equal(sourceState({ status: 'available', retrievedAt: '2026-12-12T11:00:00Z', now, maxAgeHours: 6 }), 'available');
  assert.equal(sourceState({ status: 'available', retrievedAt: '2026-12-11T00:00:00Z', now, maxAgeHours: 6 }), 'stale');
  assert.equal(sourceState({ status: 'unavailable', retrievedAt: '2026-12-12T11:00:00Z', now }), 'unavailable');
  assert.deepEqual(featureStatus({ malformed: true }), { label: 'Malformed', state: 'malformed' });
});
