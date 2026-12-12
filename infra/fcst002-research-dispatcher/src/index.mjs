// Approval-gated isolated dispatcher template. No production bindings, data
// storage, or credentials are present in this source file.

const CADENCE_HOURS = 6;
const MAX_ATTEMPTS = 2;

function slotAt(now) {
  const value = new Date(now);
  value.setUTCMinutes(0, 0, 0);
  value.setUTCHours(Math.floor(value.getUTCHours() / CADENCE_HOURS) * CADENCE_HOURS);
  return value.toISOString().replace('.000Z', 'Z');
}

async function dispatch(env, slot) {
  if (!env.GITHUB_DISPATCH_TOKEN || !env.RESEARCH_REPOSITORY) {
    throw new Error('dispatcher configuration is incomplete');
  }
  const url = `https://api.github.com/repos/${env.RESEARCH_REPOSITORY}/dispatches`;
  const body = JSON.stringify({
    event_type: 'fcst-002-slot',
    client_payload: { slot_at: slot, collection_id: `fcst-002-${slot.replace(/[-:]/g, '').replace('T', 'T')}` },
  });
  let lastError;
  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt += 1) {
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Accept': 'application/vnd.github+json',
          'Authorization': `Bearer ${env.GITHUB_DISPATCH_TOKEN}`,
          'Content-Type': 'application/json',
          'User-Agent': 'SacoCast-FCST-002-dispatcher',
          'X-FCST-002-Slot': slot,
        },
        body,
      });
      if (response.status === 204) return { ok: true, attempts: attempt, slot };
      lastError = new Error(`GitHub dispatch returned HTTP ${response.status}`);
    } catch (error) {
      lastError = error;
    }
  }
  throw lastError || new Error('GitHub dispatch failed');
}

export default {
  async scheduled(controller, env) {
    const result = await dispatch(env, slotAt(controller.scheduledTime));
    console.log(JSON.stringify({ task: 'FCST-002', event: 'dispatch', slot: result.slot, attempts: result.attempts }));
  },
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/health') return new Response('not found', { status: 404 });
    return Response.json({ task: 'FCST-002', service: 'research-dispatcher', active: false, cadence_hours: CADENCE_HOURS });
  },
};
