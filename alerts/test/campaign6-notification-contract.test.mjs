import test from 'node:test';
import assert from 'node:assert/strict';
import { notificationEligibility, normalizeNotificationMetadata, withNotificationMetadata } from '../src/notification-contract.mjs';

const now = Date.parse('2026-12-12T18:00:00Z');
const qualified = {
  locationId: 'portland-8418150', sourceRole: 'observation', sourceId: 'noaa-coops-8418150',
  sourceTime: '2026-12-12T17:50:00Z', validFrom: null, validTo: null,
  freshness: 'fresh', maturity: 'scientifically_qualified_observation',
};

test('qualified notification metadata is normalized and eligible', () => {
  const normalized = normalizeNotificationMetadata(qualified);
  assert.equal(normalized.locationId, 'portland-8418150');
  assert.equal(notificationEligibility(qualified, { allowedLocations: ['portland-8418150'], now }).eligible, true);
});

test('research, stale, malformed and wrong-location candidates fail closed', () => {
  assert.equal(notificationEligibility({ ...qualified, maturity: 'hypothetical_research_scenario' }, { now }).reason, 'maturity_not_eligible');
  assert.equal(notificationEligibility({ ...qualified, freshness: 'stale' }, { now }).reason, 'freshness_not_eligible');
  assert.equal(notificationEligibility({ ...qualified, sourceTime: 'bad' }, { now }).reason, 'source_time_malformed');
  assert.equal(notificationEligibility({ ...qualified }, { allowedLocations: ['camp-ellis'], now }).reason, 'location_not_qualified');
});

test('validity windows are enforced independently of source freshness', () => {
  assert.equal(notificationEligibility({ ...qualified, validFrom: '2026-12-12T18:01:00Z' }, { now }).reason, 'validity_window_not_started');
  assert.equal(notificationEligibility({ ...qualified, validTo: '2026-12-12T17:59:59Z' }, { now }).reason, 'validity_window_expired');
  assert.equal(notificationEligibility({ ...qualified, validFrom: 'bad' }, { now }).reason, 'valid_from_malformed');
  assert.equal(notificationEligibility({ ...qualified, validTo: 'bad' }, { now }).reason, 'valid_to_malformed');
  assert.equal(notificationEligibility({ ...qualified, validFrom: '2026-12-12T17:00:00Z', validTo: '2026-12-12T19:00:00Z' }, { now }).eligible, true);
});

test('metadata is explicit in an assembled payload and incomplete values reject', () => {
  const payload = withNotificationMetadata({ title: 'SacoCast' }, qualified);
  assert.equal(payload.notificationMetadata.sourceRole, 'observation');
  assert.throws(() => withNotificationMetadata({}, { locationId: 'x' }), /incomplete/);
});
