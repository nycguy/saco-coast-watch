# Physical iPhone acceptance procedure

Owner-assisted acceptance is required before any claim about installed PWA,
VoiceOver, lock-screen delivery or iPhone notification behavior. Use a
nonproduction hosted candidate only. Do not enter subscriber credentials,
VAPID keys, private GIS links or production URLs.

1. Open the review candidate in Safari over HTTPS, record the candidate URL
   and commit SHA, then confirm the footer says `development-only`.
2. Use Share → Add to Home Screen. Reopen from the Home Screen and confirm the
   standalone shell, safe-area spacing, readable controls and no horizontal
   clipping in portrait and landscape.
3. With VoiceOver enabled, traverse the skip link, task navigation, location
   selector, source dialog, tables, map fallback/feature list and Monitor
   controls. Every unavailable or research-only state must be announced with
   its label; no map canvas is the sole source of meaning.
4. Exercise Monitor preferences and the deterministic “Prepare test
   notification” path. Confirm it says local review fixture and does not ask
   for enrollment or contact a backend unless a separately authorized test
   environment is being used.
5. If a separately authorized push test is supplied, verify permission,
   foreground receipt, background receipt, lock-screen receipt, click-through,
   duplicate suppression and fresh-data navigation. Use only a test event and
   delete the test subscription afterward.
6. Record device model/iOS, Safari version, candidate SHA, UTC test time,
   viewport orientation, VoiceOver result and push result in the owner report.

Go/no-go: any missing source label, clipped control, unexpected private-data
request, stale-data claim, production endpoint, or unverified notification
receipt is a no-go. This procedure does not authorize production deployment.
