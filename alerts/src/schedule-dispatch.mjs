const API = 'https://api.github.com';
const DEFAULT_REPOSITORY = 'nycguy/saco-coast-watch';
const RETRY_DELAYS_MS = [0, 1000, 3000];

export const REFRESH_CRON = '*/10 * * * *';
export const HISTORY_CRON = '*/15 * * * *';

export function eventForCron(cron) {
  if (cron === REFRESH_CRON) return 'sacocast-refresh';
  if (cron === HISTORY_CRON) return 'sacocast-history';
  return null;
}

const delay = ms => ms ? new Promise(resolve => setTimeout(resolve, ms)) : Promise.resolve();

export async function dispatchRepositoryEvent(env, eventType, fetchImpl = fetch, delayImpl = delay) {
  const token = env.SACOCAST_GITHUB_TOKEN;
  const repository = env.SACOCAST_GITHUB_REPOSITORY || DEFAULT_REPOSITORY;
  if (!token) return { status: 'disabled', eventType, reason: 'scheduler token is not configured' };
  if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(repository)) {
    return { status: 'failed', eventType, reason: 'scheduler repository is invalid' };
  }
  let lastError = 'GitHub dispatch failed';
  for (let index = 0; index < RETRY_DELAYS_MS.length; index += 1) {
    await delayImpl(RETRY_DELAYS_MS[index]);
    try {
      const response = await fetchImpl(API + '/repos/' + repository + '/dispatches', {
        method: 'POST',
        headers: {
          Accept: 'application/vnd.github+json',
          Authorization: 'Bearer ' + token,
          'X-GitHub-Api-Version': '2022-11-28',
          'User-Agent': 'SacoCast-Cron-Dispatcher',
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          event_type: eventType,
          client_payload: {
            source: 'sacocast-cloudflare-cron',
            dispatched_at: new Date().toISOString()
          }
        })
      });
      if (response.status === 204) return { status: 'dispatched', eventType, attempts: index + 1 };
      lastError = 'GitHub dispatch returned HTTP ' + response.status;
      if (response.status >= 400 && response.status < 500 && response.status !== 429) break;
    } catch (error) {
      lastError = String(error?.message || error);
    }
  }
  return { status: 'failed', eventType, reason: lastError };
}

export async function dispatchForCron(env, cron, fetchImpl = fetch, delayImpl = delay) {
  const eventType = eventForCron(cron);
  if (!eventType) return { status: 'ignored', cron };
  return dispatchRepositoryEvent(env, eventType, fetchImpl, delayImpl);
}
