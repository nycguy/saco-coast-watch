import assert from 'node:assert/strict';
import test from 'node:test';
import {buildSignalBoard,signalThresholdBand} from '../js/signal-board.js';

const AT=Date.parse('2026-03-08T12:00:00Z');
function fixture(overrides={}){
  const briefing={
    generated_at:'2026-03-08T11:55:00Z',
    current_snapshot:{snapshot_at:'2026-03-08T11:55:00Z',water:{latest_observed_ft:10.5,latest_observed_at:'2026-03-08T11:55:00Z'}},
    forecast_change_24h:{comparison:{baseline_at:'2026-03-07T12:10:00Z',previous_peak_ft:10.1,current_peak_ft:11.2}},
    ...overrides.briefing
  };
  return buildSignalBoard({
    briefing,
    observations:[{t:'2026-03-08T11:58:00Z',v:10.5}],
    forecast:[
      {t:'2026-03-08T10:00:00Z',v:10.2},
      {t:'2026-03-08T13:00:00Z',v:11.2},
      {t:'2026-03-10T11:00:00Z',v:11.7}
    ],
    tide:[{t:'2026-03-08T11:55:00Z',v:9.9}],
    alerts:[],
    ...overrides
  },AT);
}

test('normal supported board keeps source roles and fixed windows',()=>{
  const board=fixture();
  assert.equal(board.state,'SUPPORTED');
  assert.equal(board.forecast24.peak.v,11.2);
  assert.equal(board.forecast72.peak.v,11.7);
  assert.equal(board.comparison24.delta,1.1);
  assert.match(board.drivers.find(row=>row.label==='Astronomical tide at the observation').role,/astronomical/);
  assert.match(board.notes.join(' '),/Camp Ellis/);
});

test('elapsed forecast values are excluded from both future windows',()=>{
  const board=fixture({forecast:[{t:'2026-03-08T11:00:00Z',v:14},{t:'2026-03-08T13:00:00Z',v:11.2},{t:'2026-03-09T13:00:00Z',v:11.7}]});
  assert.equal(board.forecast24.peak.v,11.2);
  assert.equal(board.forecast72.peak.v,11.7);
  assert.notEqual(board.forecast24.peak.v,14);
});

test('stale current data is limited and never becomes an all-clear',()=>{
  const board=fixture({observations:[{t:'2026-03-08T09:00:00Z',v:9.8}]});
  assert.equal(board.state,'LIMITED DATA');
  assert.match(board.conclusion,/limited data|not an all-clear/i);
});

test('missing current and forecast data is unknown',()=>{
  const board=fixture({briefing:{},observations:[],forecast:[],alerts:[]});
  assert.equal(board.state,'UNKNOWN');
  assert.match(board.conclusion,/not enough valid current or forecast data/i);
});

test('malformed forecast and alerts are explicit',()=>{
  const board=fixture({forecast:[{t:'not-a-time',v:'not-a-number'}],alerts:[{event:''}]});
  assert.equal(board.forecast24.status,'malformed');
  assert.equal(board.alerts.status,'malformed');
  assert.equal(board.state,'LIMITED DATA');
});

test('contradictory live and captured observations produce mixed evidence',()=>{
  const board=fixture({briefing:{current_snapshot:{snapshot_at:'2026-03-08T11:55:00Z',water:{latest_observed_ft:12.0,latest_observed_at:'2026-03-08T11:55:00Z'}}}});
  assert.equal(board.state,'MIXED EVIDENCE');
  assert.ok(board.contradictions.length);
  assert.match(board.conclusion,/disagree|withholds an all-clear/i);
});

test('fixed comparison remains UTC-stable across a DST boundary',()=>{
  const at=Date.parse('2026-11-01T17:00:00Z');
  const board=buildSignalBoard({briefing:{generated_at:'2026-11-01T16:55:00Z',current_snapshot:{snapshot_at:'2026-11-01T16:55:00Z',water:{latest_observed_ft:10,latest_observed_at:'2026-11-01T16:55:00Z'}},forecast_change_24h:{comparison:{baseline_at:'2026-10-31T17:10:00Z',previous_peak_ft:10,current_peak_ft:10.5}}},observations:[{t:'2026-11-01T16:58:00Z',v:10}],forecast:[{t:'2026-11-01T18:00:00Z',v:10.5},{t:'2026-11-02T18:00:00Z',v:10.6}],alerts:[]},at);
  assert.equal(board.comparison24.status,'available');
  assert.equal(board.comparison24.delta,.5);
});

test('Portland threshold boundaries are exact',()=>{
  assert.equal(signalThresholdBand(11.99).key,'below_minor');
  assert.equal(signalThresholdBand(12).key,'minor');
  assert.equal(signalThresholdBand(13).key,'moderate');
  assert.equal(signalThresholdBand(14).key,'major');
});

test('official alerts retain links and role separation',()=>{
  const board=fixture({alerts:[{event:'Coastal Flood Advisory',url:'https://www.weather.gov/example'}]});
  assert.equal(board.alerts.status,'available');
  assert.equal(board.alerts.rows[0].url,'https://www.weather.gov/example');
  assert.match(board.alerts.rows[0].source,/NWS official alert/);
  assert.notEqual(board.alerts.rows[0].source,'NOAA operational model guidance');
});

test('GeoJSON NWS alerts normalize event, id link, and properties role',()=>{
  const board=fixture({alerts:[{id:'https://api.weather.gov/alerts/123',properties:{event:'Coastal Flood Advisory'}}]});
  assert.equal(board.alerts.status,'available');
  assert.equal(board.alerts.rows[0].event,'Coastal Flood Advisory');
  assert.equal(board.alerts.rows[0].url,'https://api.weather.gov/alerts/123');
});

test('alert transport failure is unavailable rather than no-alert',()=>{
  const board=fixture({alertError:'HTTP 503'});
  assert.equal(board.alerts.status,'unavailable');
  assert.equal(board.state,'LIMITED DATA');
  assert.match(board.conclusion,/limited data|not an all-clear/i);
});

test('stale briefing and partially malformed forecast force limited data',()=>{
  const stale=fixture({briefing:{generated_at:'2026-03-08T08:00:00Z'},forecast:[{t:'2026-03-08T13:00:00Z',v:11.2},{t:'bad',v:11.3}]});
  assert.equal(stale.state,'LIMITED DATA');
  assert.equal(stale.forecast24.status,'malformed');
});

test('decoder-reported contradictory model data produces mixed evidence',()=>{
  const board=fixture({modelError:'Contradictory model guidance at one or more timestamps'});
  assert.equal(board.state,'MIXED EVIDENCE');
  assert.match(board.contradictions.join(' '),/decoder rejected contradictory/i);
});

test('last-known-good delivery is labeled and limits status',()=>{
  const board=fixture({deliveryMode:'browser-last-known-good'});
  assert.equal(board.state,'LIMITED DATA');
  assert.match(board.notes.join(' '),/last-known-good/);
});

test('last-known-good input is visible as stale rather than discarded or promoted',()=>{
  const board=buildSignalBoard({briefing:{},lastKnownGood:{generated_at:'2026-03-08T08:00:00Z',current_snapshot:{snapshot_at:'2026-03-08T08:00:00Z',water:{latest_observed_ft:10,latest_observed_at:'2026-03-08T08:00:00Z'}}},observations:[],forecast:[],alerts:[]},AT);
  assert.equal(board.current.status,'stale');
  assert.equal(board.state,'LIMITED DATA');
  assert.match(board.current.label,/10\.00 ft/);
});

test('candidate boundary explicitly rejects local impact and splashover claims',()=>{
  const board=fixture();
  const text=JSON.stringify(board);
  assert.match(text,/outside this candidate/);
  assert.doesNotMatch(text,/property-level flood depth|road closure|routing recommendation/i);
});
