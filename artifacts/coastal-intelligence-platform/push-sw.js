/* Development-only Coastal Intelligence Platform push namespace. */
'use strict';
const SCOPE = new URL(self.registration.scope);
const APPLICATION = 'Coastal Intelligence Platform';
const TAG_PREFIX = 'coastal-intelligence-platform';
self.addEventListener('push', event => event.waitUntil((async () => {
  if (!event.data) return;
  let message; try { message = event.data.json(); } catch (_) { return; }
  if (!message || message.application !== APPLICATION) return;
  const title = typeof message.title === 'string' ? message.title.slice(0, 120) : APPLICATION;
  const body = typeof message.body === 'string' ? message.body.slice(0, 280) : 'A coastal source changed.';
  await self.registration.showNotification(title, { body, tag: TAG_PREFIX + '-' + (message.kind || 'update'), renotify: false, silent: message.silent === true, data: { url: SCOPE.href } });
})()));
