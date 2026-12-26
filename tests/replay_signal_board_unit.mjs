import assert from 'node:assert/strict';
import test from 'node:test';
import {DEFAULT_FIXTURE,runReplay} from '../scripts/replay_signal_board.mjs';

test('Signal Board replay fixture matrix passes the production contract',()=>{
  const report=runReplay(DEFAULT_FIXTURE);
  assert.equal(report.length,12);
  assert.deepEqual(report.filter(row=>!row.pass),[]);
});
