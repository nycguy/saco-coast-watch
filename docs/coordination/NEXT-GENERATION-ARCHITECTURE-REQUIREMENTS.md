# Next-generation SacoCast architecture requirements amendment

**Applies to:** `docs/engineering/ARCHITECTURE.md`, `docs/engineering/ADR-001-product-separation.md`, UX-004 and later integration work  
**Authority:** Owner-authorized online-first decision, 2026-12-12  
**Production effect:** None

## Required architecture posture

The next-generation SacoCast experience is an online-first static PWA with a separately protected notification backend. It is not an offline-first application.

### Frontend boundary

- GitHub Pages remains the preferred frontend host.
- The application must ship a valid web app manifest with stable `id`, standalone display, scope, start URL, SacoCast ordinary and maskable icons, theme/background colors and correct asset paths.
- The installed experience must remain branded and usable without Safari browser navigation controls.
- The service worker must remain minimal and versioned. Its responsibilities are push receipt, visible notification display, click/deep-link handling, best-effort app badge and narrowly scoped static shell caching.
- The service worker must not maintain an offline coastal observation, forecast, history or map database.
- Any cached shell or retained artifact must display its retrieval time and status. It must not be described as a current observation, current forecast or active official alert.
- Notification-click routes must trigger a fresh data request before rendering a current conclusion.

### Backend boundary

- Subscription registration, preferences, event evaluation, queueing, retries, deduplication, lifecycle state, expired-subscription cleanup, test-notification authorization and private health records must remain outside the public static artifact.
- VAPID private keys, backend tokens, subscription endpoints, encryption keys, device credentials, raw delivery logs and subscriber identifiers must never appear in frontend JavaScript, public JSON, GitHub artifacts or repository history.
- The Worker must enforce origin/CSRF protections, rate limits, input validation, credential ownership and bounded payload sizes.
- The D1 schema must use additive migrations, indexes for device/event lookup, idempotent delivery keys and explicit retention/deletion rules.
- A scheduler may evaluate sources while no browser is open. Time windows are evaluated in explicit user/location timezones, while Cloudflare cron execution is UTC.
- Free-tier exhaustion, a single source failure or a provider error must not silently fan out stale data or suppress unrelated qualified event classes.

### Scientific boundary

- Event data must carry source role, source identity, location scope, units, datum, issued/retrieved/valid times, freshness, quality state, uncertainty and qualification status.
- Official alerts, observations, astronomical predictions, official model guidance, SacoCast-derived assessments and research-only predictions must remain distinct data roles.
- A notification class is disabled when its required source is missing, stale, malformed, conflicting or datum-incompatible. The system does not emit a false cancellation or all-clear from missing input.
- Portland 12/13/14 ft MLLW thresholds remain scoped to Portland station 8418150. No other location inherits them by default.
- Unvalidated wave, splashover, flood-model, road, property or infrastructure predictions may not be operational notification inputs.

### Release boundary

- UX and backend work may be built and tested on isolated branches.
- No implementation assignment may merge into `main`, alter production subscribers, change production VAPID identity, install a recurring schedule or send a live notification without explicit owner authorization and a guarded release plan.
- Production acceptance must include physical iPhone installation, standalone launch, permission, closed/locked delivery, deep link, preference change, disable/delete and post-deployment test notification evidence.
- Automated browser evidence must be labelled as automated/emulated. It does not substitute for physical-device evidence.

## Superseded architecture assumption

Any earlier proposal that makes offline synchronization, offline maps, offline historical data or offline forecasts a first-class architectural capability is superseded for this product. A static shell cache remains an implementation convenience, not a data availability promise.

