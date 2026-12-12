import test from 'node:test';
import assert from 'node:assert/strict';
import { EASTERN_TIME_ZONE, formatEastern } from '../time-format.mjs';

test('human-facing formatter is pinned to America/New_York with explicit EST/EDT', () => {
  assert.equal(EASTERN_TIME_ZONE, 'America/New_York');
  assert.match(formatEastern('2026-01-15T17:00:00Z'), /12:00 PM EST/);
  assert.match(formatEastern('2026-07-15T16:00:00Z'), /12:00 PM EDT/);
  assert.match(formatEastern('2026-01-01T00:30:00Z'), /Dec 31.*7:30 PM EST/);
});

test('DST transition boundaries remain explicit', () => {
  assert.match(formatEastern('2026-03-08T07:30:00Z'), /3:30 AM EDT/);
  assert.match(formatEastern('2026-11-01T05:30:00Z'), /1:30 AM EDT/);
  assert.match(formatEastern('2026-11-01T06:30:00Z'), /1:30 AM EST/);
});

test('invalid values are safe and caller timezone cannot override Eastern', () => {
  assert.equal(formatEastern('not-a-time'), 'Time unavailable');
  const text = formatEastern('2026-01-15T17:00:00Z', { timeZone: 'UTC', timeZoneName: 'long' });
  assert.match(text, /Eastern Standard Time/);
  assert.doesNotMatch(text, /UTC/);
});
