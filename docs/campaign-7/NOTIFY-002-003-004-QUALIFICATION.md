# ENG-008 notification lifecycle qualification

This is a nonproduction engineering qualification. No permission request,
subscriber enrollment, Worker/D1 write, VAPID change, schedule change, live
push, OS notification or production endpoint call was performed.

| Task | Result | Evidence / remaining gate |
| --- | --- | --- |
| NOTIFY-002 | Local preference, permission, deep-link and lifecycle rehearsal qualified | `platform/controls.mjs`, platform browser smoke, `tests/platform_controls.test.mjs`; physical iPhone and real push remain owner-assisted. |
| NOTIFY-003 | Metadata eligibility is now wired into both threshold evaluation paths | `alerts/src/notification-contract.mjs`, `alerts/src/push-threshold-checks.mjs`, `alerts/src/worker.mjs`; stale, future, malformed, wrong-role, wrong-location and research-only readings fail closed. |
| NOTIFY-004 | Integrated release qualification remains open | Existing Worker/D1 and migration tests pass; real enrollment, locked/closed receipt and owner release approval are intentionally not exercised. |

Source adapters now attach location, source role/id, capture time,
freshness, maturity and bounded age. Forecast valid time remains separate from
source capture time. Email and Web Push threshold evaluators require the
shared eligibility decision before state changes or delivery. Official alert,
Portland observed water (12/13/14 ft MLLW), and bounded official forecast
classes remain distinct. Camp Ellis, wave/runup, flood-model and
infrastructure-impact notifications remain disabled by scientific gates.

## Tested safety cases

- qualified current observation sends in the local push double;
- missing metadata, stale/future source time, research-only role and malformed
  inputs send nothing and do not clear prior state;
- push provider failure remains retryable and expiry removes only the test
  device in the local double;
- Eastern notification text uses the shared `America/New_York` formatter with
  explicit EST/EDT labels;
- URL/deep-link handling is same-origin and scoped to the candidate.

The exact device protocol is in `PHYSICAL-IPHONE-ACCEPTANCE.md`. NOTIFY-005,
owner-controlled device acceptance and any production release remain separate.
