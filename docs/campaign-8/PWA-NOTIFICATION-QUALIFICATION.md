# ENG-009 Stream C: PWA and notification qualification

## Result

Stream C audited the existing Campaign VIII PWA and notification engineering
from the final integrated Campaign VIII checkpoint `f0ea6cf4d008701cd530366bf7792c19ca8b3866`.
The local, nonproduction qualification passed. This is engineering evidence
for NOTIFY-002/003 and does not close NOTIFY-004 or NOTIFY-005.

No real enrollment, permission request, push delivery, email delivery,
Worker/D1 write, subscriber change, VAPID change, schedule, deployment or
production connection was performed.

## Verified controls

| Area | Result and evidence |
| --- | --- |
| Manifest and install boundary | Root and platform manifests use `display: standalone`, `scope: ./`, relative start URLs, and the four 192/512px any/maskable icons. The platform source references the shared icons; the offline assembler copies them to the candidate root. `push-sw.js` is present in both source surfaces and the assembled candidate. |
| Standalone/Home Screen behavior | `pushCapability()` rejects iPhone/iPad user agents outside standalone with an explicit Add to Home Screen message, requires HTTPS/service worker/PushManager/Notification, and accepts the standalone simulation. A denied permission remains disabled. The browser smoke also observed zero permission calls before the enable gesture. Physical iPhone behavior remains unverified. |
| Accessible controls | The Alerts dialog has an accessible name, close button, live status regions, fieldset legends, labeled event/sound preferences, threshold controls, history refresh, test and delete controls. The dialog is the single dashboard entry point. |
| Quiet hours | The isolated `platform/controls.mjs` review surface has a normalized America/New_York quiet-hours preference and overnight/same-time boundary helper; Stream C verified those cases. The legacy root Alerts dialog and Worker event/device preference contract do not expose configurable quiet hours, so this is not claimed as an integrated root notification control. Device Focus/Silent Mode behavior remains platform-owned. |
| Delete/lifecycle | The local mock exercised authenticated `/push/devices/disable`, browser `unsubscribe()`, credential removal and the successful disabled result. Existing code keeps the saved credential when neither server cleanup nor browser unsubscribe succeeds. No live endpoint was called. |
| Deep links and payloads | Service-worker payloads accept legacy `start`/`end`/`change` plus `threshold`/`test`, bound titles/bodies, reject other applications and off-origin URLs, and use in-scope Manage Alerts fallback. Existing-window navigation, iOS-style navigation failure fallback and new-window focus are covered by the service-worker suite. |
| Shared eligibility | Email and push threshold paths both call `measurementEligibility()` from the shared NOTIFY-003 contract. Qualified values pass; research-only maturity, stale/future/malformed time, missing metadata and wrong location fail closed. |
| Validity windows | `validFrom`/`validTo` are enforced independently of source freshness; malformed, not-started and expired windows fail closed with regression coverage. |
| D1/migration boundary | All six additive migrations applied to an in-memory SQLite D1-compatible mock while preserving an existing email subscriber and email alert state. Device-owned threshold/queue rows cascade on device deletion. The rollback plan is artifact-only: expire the candidate or serve the prior candidate; it does not roll back production D1 or Worker state. |
| Candidate and legacy paths | The final offline Campaign VIII candidate assembled with 58 datasets, validated every publication hash, retained `../index.html` and `../eastcast/index.html` as legacy route metadata, and remained disconnected from production, Worker/D1 and enrollment. Root and EastCast source routes remain present. |

## Commands and results

From the Stream C worktree:

```text
python3 -m unittest tests.test_campaign8_pwa_notifications -v
7 tests, OK

SACOCAST_BROWSER_EXECUTABLE=/workspace/.sacocast-tools/browsers/chromium-1223/chrome-linux64/chrome \
SACOCAST_SMOKE_URL=http://127.0.0.1:8876/index.html \
python3 tests/push_ui_smoke.py
PASS: Create/Manage Alerts is the only dashboard entry; settings stay in the modal and work on desktop/mobile

node --test \
  alerts/test/campaign6-notification-contract.test.mjs \
  alerts/test/push-sw.test.mjs \
  alerts/test/push-validation.test.mjs \
  alerts/test/push-device-store.test.mjs \
  alerts/test/push-http.test.mjs \
  alerts/test/threshold-preferences.test.mjs \
  alerts/test/push-threshold-checks.test.mjs \
  alerts/test/email-device-sync.test.mjs \
  alerts/test/push-subscriptions_unit.mjs
59 tests, 59 pass, 0 fail

python3 -m unittest discover -s tests -q
379 tests, OK

node --test tests/*.mjs alerts/test/*.test.mjs
273 tests, 273 pass, 0 fail

python3 scripts/build_campaign8_candidate.py --output <temporary-dir> --offline \
  --commit f0ea6cf4d008701cd530366bf7792c19ca8b3866 \
  --branch implementation/coastal-platform-campaign-8
candidate_id=sacocast-campaign8-f0ea6cf4d008; datasets=58; offline=true

python3 scripts/qualify_campaign8_release.py <temporary-dir> \
  --review-url https://review.invalid/campaign8
status=qualified; candidate_id=sacocast-campaign8-f0ea6cf4d008; datasets=58; locations=8; failures=[]
```

The browser command used a local HTTP server and mocked Worker responses. It
did not exercise HTTPS, Safari, Home Screen installation, locked/closed push,
VoiceOver, or a real notification provider.

The new deterministic test file also builds an offline temporary candidate and
checks every emitted publication-manifest hash and required PWA path. The
temporary artifact is deleted after the test; no review package or production
asset is changed.

## Remaining release gates

- NOTIFY-004 remains open: integrated release qualification must be completed
  on the exact assembled candidate, including an authorized HTTPS review route,
  security/accessibility review, and owner-ready physical-device protocol.
- NOTIFY-005 remains open: it requires NOTIFY-004, OPS-001 acceptance, explicit
  owner authorization, physical iPhone Safari/Home Screen/VoiceOver review,
  and owner-controlled locked/closed push acceptance. No production test may
  be sent from this stream.
- The previously configured isolated HTTPS preview has not been independently
  rendered from the Cloud browser because the tunnel returned
  `ERR_TUNNEL_CONNECTION_FAILED`; localhost is not an owner-review URL.
- Configurable quiet hours are qualified only for the isolated platform review-control helper; they are not wired into the legacy root Alerts/Worker delivery contract and are not represented as an integrated release pass.
- Existing scientific, QA, OPS-001, production authorization and zero-cost
  restrictions remain unchanged.
