# Campaign VII physical iPhone acceptance

Owner-assisted acceptance remains open. Use only the exact HTTPS candidate URL
and commit recorded in `REVIEW-CANDIDATE.md`; do not use the production URL,
raw GitHub HTML, an artifact download, localhost or an untested renderer.

1. Open the candidate in Safari and confirm the page title, footer and
   `data/review-candidate.json` identify Campaign VII development-only.
2. Use Share → Add to Home Screen, reopen standalone, and check portrait and
   landscape safe-area spacing, no horizontal clipping, readable controls and
   touch targets.
3. With VoiceOver enabled, traverse the skip link, six-view navigation,
   location selector, source dialog, tables, atlas feature fallback and
   Monitor controls. Every unavailable/research-only state must be announced.
4. Exercise local notification preferences and “Prepare test notification”.
   Confirm it remains a local fixture and makes no permission or backend call.
5. No locked/closed notification receipt is accepted unless the owner supplies
   a separately authorized isolated test environment and owner-controlled
   device; delete its temporary subscription afterward.
6. Record device/iOS/Safari, orientation, VoiceOver result, UTC time, candidate
   SHA and push result. Any production endpoint, private-data prompt, missing
   source label, clipped control or unverified push is a no-go.

Emulation and repository-managed Chromium are engineering evidence only; they
cannot close this physical-device gate.
