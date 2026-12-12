/* SacoCast Campaign VII push boundary for the coastal-intelligence-platform namespace.
 * No offline coastal-data cache is used. */
'use strict';

const APP = 'SacoCast';
const SCOPE = new URL(self.registration.scope);
const DEFAULT_ROUTE = new URL('?view=monitor', SCOPE);
const KINDS = new Set(['official_alert', 'water_observed', 'water_forecast', 'start', 'change', 'end', 'test']);

function scopedUrl(value) {
  try {
    const url = new URL(typeof value === 'string' && value ? value : DEFAULT_ROUTE.href, SCOPE);
    return url.origin === SCOPE.origin && url.pathname.startsWith(SCOPE.pathname) && ['http:', 'https:'].includes(url.protocol) ? url : null;
  } catch (_) { return null; }
}

function text(value, fallback, limit) {
  return typeof value === 'string' && value.trim() ? value.trim().slice(0, limit) : fallback;
}

async function showNotification(title, options) {
  try {
    await self.registration.showNotification(title, options);
  } catch (error) {
    // Keep delivery possible on implementations that reject standard options.
    if (!(error instanceof TypeError) && error?.name !== 'TypeError') throw error;
    const fallback = { ...options };
    delete fallback.silent;
    delete fallback.renotify;
    await self.registration.showNotification(title, fallback);
  }
}

self.addEventListener('push', event => event.waitUntil((async () => {
  if (!event.data) return;
  let message;
  try { message = event.data.json(); } catch (_) { return; }
  if (!message || message.application !== APP || !KINDS.has(message.kind)) return;
  const url = scopedUrl(message.url);
  if (!url || (message.url && !scopedUrl(message.url))) return;
  const eventId = typeof message.eventId === 'string' && /^[a-zA-Z0-9:_-]{1,120}$/.test(message.eventId) ? message.eventId : 'general';
  await showNotification(text(message.title, 'SacoCast Coastal Update', 120), {
    body: text(message.body, 'A qualified coastal source changed.', 280),
    tag: `sacocast-${eventId}-${message.kind}`,
    renotify: false,
    silent: message.silent === true,
    icon: new URL('sacocast-app-icon-192.png', SCOPE).href,
    badge: new URL('sacocast-maskable-192.png', SCOPE).href,
    data: { url: url.href, freshDataRequired: true },
  });
})()));

self.addEventListener('notificationclick', event => {
  event.notification.close();
  event.waitUntil((async () => {
    const url = scopedUrl(event.notification.data?.url) || DEFAULT_ROUTE;
    const windows = await clients.matchAll({ type: 'window', includeUncontrolled: true }).catch(() => []);
    const existing = windows.find(client => scopedUrl(client.url));
    if (existing?.navigate) {
      try { await existing.navigate(url.href); await existing.focus?.(); return; } catch (_) { /* openWindow fallback */ }
    }
    const opened = await clients.openWindow?.(url.href).catch(() => null);
    await opened?.focus?.();
  })());
});
