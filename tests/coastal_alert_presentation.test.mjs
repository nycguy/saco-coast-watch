import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const context = {Date, console, dayTime:value => new Date(value).toISOString().slice(0, 16).replace('T', ' ')};
vm.createContext(context);
const source = fs.readFileSync(new URL('../js/hazards.js', import.meta.url), 'utf8');
vm.runInContext(`${source}\nthis.presentation={officialAlertPresentation,officialAlertCompact,windGustPresentation,portlandWaterPresentation};`, context);
const presentation = context.presentation;

test('official coastal alert presentation keeps warning/watch precedence and validity', () => {
  const at = Date.parse('2026-09-29T12:00:00Z');
  const rows = presentation.officialAlertPresentation([
    {event:'Coastal Flood Watch', effective:'2026-09-29T12:00:00Z', ends:'2026-09-29T18:00:00Z'},
    {event:'Coastal Flood Warning', effective:'2026-09-29T10:00:00Z', ends:'2026-09-29T16:00:00Z', area:'Cumberland County', headline:'Protect life and property.', description:'Move to higher ground.', source:'NWS point alert feed', url:'https://www.weather.gov/gyx'},
    {event:'Expired Warning', effective:'2026-09-28T10:00:00Z', ends:'2026-09-29T11:00:00Z'},
    {event:'Future Warning', effective:'2026-09-29T13:00:00Z', ends:'2026-09-29T18:00:00Z'}
  ], at);
  assert.deepEqual(Array.from(rows, row => row.kind), ['Warning', 'Watch']);
  assert.equal(rows[0].area, 'Cumberland County');
  assert.equal(rows[0].source, 'NWS point alert feed');
  assert.equal(rows[0].description, 'Move to higher ground.');
});

test('official alert presentation falls back to a valid expiry', () => {
  const rows = presentation.officialAlertPresentation([
    {event:'Coastal Flood Warning', effective:'2026-09-29T10:00:00Z', ends:'not-a-time', expires:'2026-09-29T16:00:00Z'}
  ], Date.parse('2026-09-29T12:00:00Z'));
  assert.equal(rows.length, 1);
  assert.equal(rows[0].validThrough, Date.parse('2026-09-29T16:00:00Z'));
});

test('official alert presentation rejects a malformed supplied start', () => {
  const rows = presentation.officialAlertPresentation([
    {event:'Coastal Flood Warning', effective:'not-a-time', onset:'2026-09-29T10:00:00Z', ends:'2026-09-29T16:00:00Z'}
  ], Date.parse('2026-09-29T12:00:00Z'));
  assert.equal(rows.length, 0);
});

test('wind and Portland presentations state missing guidance and datum context', () => {
  const gust = presentation.windGustPresentation({gust_guidance:{status:'missing', message:'No gust values were returned.', checked_at:'2026-09-29T12:00:00Z'}}, Date.parse('2026-09-29T12:00:00Z'));
  assert.equal(gust.value, 'Unavailable');
  assert.match(gust.detail, /No gust values/);
  const water = presentation.portlandWaterPresentation({station:'8418150', datum:'MLLW', forecast_kind:'total-water guidance', thresholds_ft_mllw:{minor:12, moderate:13, major:14}, forecast_peak_24h_ft:11.74});
  assert.equal(water.value, '11.74 ft');
  assert.match(water.detail, /total-water guidance/);
  assert.match(water.detail, /below Minor Flood/);
  assert.equal(presentation.portlandWaterPresentation({forecast_peak_24h_ft:11.74}).value, 'Unavailable');
});
