import test from 'node:test';
import assert from 'node:assert/strict';
import { dispatchForCron, eventForCron, REFRESH_CRON, HISTORY_CRON } from '../src/schedule-dispatch.mjs';

test('maps the independent cron expressions to narrow repository events', () => {
  assert.equal(eventForCron(REFRESH_CRON), 'sacocast-refresh');
  assert.equal(eventForCron(HISTORY_CRON), 'sacocast-history');
  assert.equal(eventForCron('* * * * *'), null);
});

test('fails closed without a scheduler secret and never calls GitHub', async () => {
  let calls = 0;
  const result = await dispatchForCron({}, REFRESH_CRON, async () => { calls += 1; });
  assert.equal(result.status, 'disabled');
  assert.equal(calls, 0);
});

test('retries transient GitHub failures with bounded backoff', async () => {
  const responses = [{ status: 503 }, { status: 429 }, { status: 204 }];
  const waits = [];
  const result = await dispatchForCron(
    { SACOCAST_GITHUB_TOKEN: 'test-token' },
    REFRESH_CRON,
    async (_url, request) => {
      assert.equal(request.method, 'POST');
      assert.equal(request.headers.Authorization, 'Bearer test-token');
      assert.equal(JSON.parse(request.body).event_type, 'sacocast-refresh');
      return responses.shift();
    },
    async ms => waits.push(ms)
  );
  assert.equal(result.status, 'dispatched');
  assert.equal(result.attempts, 3);
  assert.deepEqual(waits, [0, 1000, 3000]);
});

test('does not retry non-rate-limited client errors', async () => {
  let calls = 0;
  const result = await dispatchForCron(
    { SACOCAST_GITHUB_TOKEN: 'test-token' },
    HISTORY_CRON,
    async () => { calls += 1; return { status: 401 }; },
    async () => {}
  );
  assert.equal(result.status, 'failed');
  assert.equal(calls, 1);
});
