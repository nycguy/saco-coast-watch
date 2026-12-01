import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source = fs.readFileSync(new URL('../js/wave-runup.js', import.meta.url), 'utf8');
const at = Date.parse('2026-12-01T00:30:00Z');
const context = vm.createContext({
  Date,
  Number,
  Array,
  Math,
  document: {},
  now: () => at,
  hasNumericValue: value => typeof value === 'number' && Number.isFinite(value),
  state: {
    campEllis: {
      series: [
        {time: '2026-11-30T23:00:00Z', total_water_ft_mllw: 12.0},
        {time: '2026-12-01T00:00:00Z', total_water_ft_mllw: 15.0},
        {time: '2026-12-01T01:00:00Z', total_water_ft_mllw: 10.0},
        {time: '2026-12-01T04:00:00Z', total_water_ft_mllw: 11.2},
        {time: '2026-12-02T04:00:00Z', total_water_ft_mllw: 10.8},
      ],
    },
  },
});
vm.runInContext(source, context);

assert.equal(context.campEllisPeakInHours(24, at).v, 11.2, 'elapsed maximum must not be shown as upcoming');
assert.equal(context.campEllisPeakInHours(72, at).v, 11.2);
assert.equal(context.campEllisPeakInHours(0.25, at), null, 'no future value in window is unavailable');
assert.deepEqual(context.campEllisFutureSeries(at).map(point => point.v), [12, 15, 10, 11.2, 10.8]);
console.log('PASS: Camp Ellis future-window peak logic excludes elapsed forecast values.');
