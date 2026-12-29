import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const context = {Date, console, dayTime:value => new Date(value).toISOString().slice(0, 16).replace('T', ' ')};
vm.createContext(context);
const source = fs.readFileSync(new URL('../js/hazards.js', import.meta.url), 'utf8');
vm.runInContext(`${source}\nthis.presentation={officialAlertPresentation,officialAlertCompact,officialAlertFacts,officialAlertFullText,windGustPresentation,portlandWaterPresentation};`, context);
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

test('same December 29 Small Craft Advisory from point and marine feeds renders once with both sources and links', () => {
  const alert = (source, url) => ({
    product_id: 'urn:oid:2.49.0.1.840.0.small-craft-dec-29', source, url,
    event: 'Small Craft Advisory', effective: '2026-12-29T10:00:00Z', ends: '2026-12-29T22:00:00Z',
    area: 'Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM',
    headline: 'Small Craft Advisory until 5 PM EST',
    description: 'WHAT...South winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 feet.',
    instruction: 'Boaters should use extra caution.'
  });
  const rows = presentation.officialAlertPresentation([
    alert('NWS point alert feed', 'https://api.weather.gov/alerts/point-copy'),
    alert('NWS marine alert feed', 'https://api.weather.gov/alerts/marine-copy')
  ], Date.parse('2026-12-29T12:00:00Z'));
  assert.equal(rows.length, 1);
  assert.equal(rows[0].sources.join(' / '), 'NWS point alert feed / NWS marine alert feed');
  assert.deepEqual(Array.from(rows[0].urls), ['https://api.weather.gov/alerts/point-copy', 'https://api.weather.gov/alerts/marine-copy']);
  assert.match(presentation.officialAlertFacts(rows[0]), /South winds/);
  assert.equal(presentation.officialAlertFullText(rows[0]).length, 3);
});

test('feed URL id plus CAP product id still falls back to exact advisory identity', () => {
  const base = {event:'Small Craft Advisory', effective:'2026-12-29T10:00:00Z', ends:'2026-12-29T22:00:00Z', area:'Coastal waters ANZ154', headline:'Small Craft Advisory', description:'Southwest winds 20 to 30 kt with gusts up to 35 kt and seas 13 to 18 ft.', instruction:'Use caution.'};
  const rows = presentation.officialAlertPresentation([
    {...base, id:'https://api.weather.gov/alerts/point-feed-copy', source:'NWS point alert feed'},
    {...base, product_id:'urn:oid:example-cap-product', source:'NWS marine alert feed', geocode:{UGC:['ANZ154']}, parameters:{VTEC:['/O.NEW.KGYX.SC.Y.0104.']}}
  ], Date.parse('2026-12-29T12:00:00Z'));
  assert.equal(rows.length, 1);
  assert.deepEqual(Array.from(rows[0].sources), ['NWS point alert feed', 'NWS marine alert feed']);
});

test('same-named advisories with different boundaries, content, or overlapping periods remain separate', () => {
  const base = {event:'Small Craft Advisory', effective:'2026-12-29T10:00:00Z', ends:'2026-12-29T22:00:00Z', area:'ANZ154', headline:'Small Craft Advisory', description:'Winds 15 kt. Seas 4 to 6 feet.', instruction:'Use caution.'};
  const rows = presentation.officialAlertPresentation([
    base,
    {...base, area:'ANZ155'},
    {...base, description:'Winds 20 kt. Seas 6 to 8 feet.'},
    {...base, effective:'2026-12-29T12:00:00Z', ends:'2026-12-30T00:00:00Z'}
  ], Date.parse('2026-12-29T12:00:00Z'));
  assert.equal(rows.length, 4);
});

test('fallback dedupe keeps products with different NWS parameters separate', () => {
  const base = {event:'Small Craft Advisory', effective:'2026-12-29T10:00:00Z', ends:'2026-12-29T22:00:00Z', area:'ANZ154', headline:'Small Craft Advisory', description:'Winds 15 to 20 kt. Seas 4 to 6 feet.', instruction:'Use caution.', parameters:{windSpeed:['15 to 20 kt']}};
  const rows = presentation.officialAlertPresentation([base, {...base, parameters:{windSpeed:['20 to 25 kt']}}], Date.parse('2026-12-29T12:00:00Z'));
  assert.equal(rows.length, 2);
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
