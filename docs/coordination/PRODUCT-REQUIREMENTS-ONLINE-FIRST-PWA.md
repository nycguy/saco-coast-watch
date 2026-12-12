# SacoCast online-first PWA and push-notification requirements

**Decision date:** 2026-12-12  
**Authority:** Owner-authorized product decision  
**Applies to:** UX-001, UX-002, UX-004, next-generation architecture, NOTIFY-001 and later implementation/release assignments  
**Production effect of this record:** None. This is a coordination and requirements record only.

## 1. Product decision

SacoCast is an **online-first Progressive Web App**, optimized first for iPhone and also designed for high-quality tablet and desktop use.

The installed iPhone experience must behave like a standalone application: it uses the SacoCast manifest, icon set and launch identity, and it does not present Safari browser navigation controls when launched from the Home Screen. The app remains a web application hosted at the existing GitHub Pages URL. Native iOS development, App Store distribution and paid Apple Developer membership are outside scope.

The product does not need to work offline. A minimal service worker and narrowly scoped static asset caching remain acceptable where they support installation, startup performance, notification handling and lifecycle reliability. Cached data must never be presented as a current observation, current forecast or current official alert.

## 2. Owner-authorized requirements

| ID | Requirement | Acceptance boundary |
|---|---|---|
| PWA-001 | Install from Safari to the iPhone Home Screen | Physical iPhone verification required; browser emulation is not sufficient |
| PWA-002 | Launch in standalone/native-like mode | Manifest `display: standalone` and correct `id`, icons, scope and start URL; no Safari navigation chrome in the installed app |
| PWA-003 | Preserve SacoCast identity | Manifest, Apple touch icon, ordinary/maskable icons, favicon, notification presentation and launch behavior use the maintained SacoCast brand |
| PWA-004 | Support Web Push while the app is closed or not active | Permission is requested only after an explicit user gesture; the service worker displays a user-visible notification for each accepted push |
| PWA-005 | Integrate with iPhone Lock Screen and Notification Center | Physical iPhone acceptance must observe delivery while locked; paired Apple Watch mirroring is desirable where the owner has a supported device, not a hard gate |
| PWA-006 | Offer configurable notification preferences | Locations, categories, minimum severity, forecast lead time, quiet hours, critical-hazard behavior, recent history, test, disable and delete-subscription flows |
| PWA-007 | Keep operating cost at zero recurring cost | No paid API, paid notification provider, paid Apple membership or automatic paid-tier upgrade may be introduced without a new owner decision |
| PWA-008 | Support multiple monitored public coastal locations where qualified | Location profiles must carry source applicability and location-specific thresholds; no private address is required for the first release |
| PWA-009 | Support cross-platform Web Push where standards and source contracts allow | iPhone/iPad Home Screen web app is the primary acceptance target; Android and desktop compatibility are qualification targets |
| PWA-010 | Keep live-data truth visible | Every notification and screen state identifies source role, location, severity, relevant time window and freshness/quality; stale or unavailable data is never silently promoted to current |

## 3. Explicitly out of scope

The following are not product requirements and must not drive architecture or implementation effort:

- Offline-first application behavior.
- Offline maps, offline historical data, offline forecast access or offline synchronization.
- Comprehensive offline caching of coastal observations or forecasts.
- Native iOS application development.
- Apple App Store distribution.
- Paid Apple Developer membership.
- Paid notification services.

An offline or degraded screen may explain that the network is unavailable and show the retrieval time of a locally retained shell or explicitly labelled review artifact. It must not imply that the displayed coastal condition is current.

## 4. Notification scope

The notification system is event-driven and configurable. It may support the following only when the underlying source or model is qualified for operational use:

1. Official NWS coastal flood watches, warnings and advisories.
2. Qualified forecast water-level threshold exceedances.
3. Qualified observed water-level threshold exceedances.
4. Material change in forecast flood severity.
5. Significant change in forecast storm surge.
6. Scientifically qualified nearshore wave and splashover hazards.
7. Scientifically validated local flood-model predictions.
8. Potential impacts to monitored roads, properties and coastal infrastructure, only after the relevant exposure and prediction gates pass.
9. Significant coastal events inside a user-selected forecast window.
10. Material updates to an already communicated hazard.
11. Hazard cancellation, expiration or improving conditions.
12. Significant coastal event briefings.

Experimental, synthetic, fixture-only, research-only or unvalidated predictions are excluded from operational hazard notification. They may be displayed in a clearly marked research surface and may not be delivered as if they were alerts.

### Portland threshold rule

The established Portland gauge thresholds remain authoritative for Portland station 8418150:

- Minor: **12.0 ft MLLW**
- Moderate: **13.0 ft MLLW**
- Major: **14.0 ft MLLW**

Those thresholds must be stored with station, datum and source scope. They must not be copied to another gauge, beach, road, property or model domain without a documented scientific justification and a separate qualified threshold record.

Notifications must distinguish, in both machine-readable data and user-facing copy:

- Official government alert.
- Measured observation.
- Astronomical prediction.
- Official forecast or model guidance.
- SacoCast-derived forecast assessment.
- Scientifically qualified infrastructure-impact prediction.
- Research-only or unavailable state.

## 5. Preference and permission UX

The request for notification permission must be deliberate and user initiated. Do not call the permission prompt on first page load. The first request must follow an explanatory screen or control, an explicit user gesture and a clear description of the categories that will be enabled.

The iPhone-first Monitor experience must provide:

- Enable or disable notifications.
- Choose one or more monitored public locations.
- Choose notification categories.
- Select minimum hazard severity.
- Select forecast lead times.
- Configure quiet hours.
- Configure critical-hazard behavior, including the distinction between app preferences and operating-system settings.
- Review recent notification events and their source/time labels.
- Send a controlled test notification.
- Inspect browser and operating-system permission state.
- Troubleshoot installation, permission and delivery problems.
- Unsubscribe and delete the device subscription.

The UX should favor one actionable notification per meaningful event transition, use deduplication and cooldowns, and avoid repeating unchanged conditions. Improving or expired conditions may be communicated when they materially change the user's prior state. The product must supplement, not replace, official emergency warning systems.

## 6. Amendments to UX-001 and UX-002

These requirements amend the completed UX-001 brief and the UX-002 handoff/acceptance package without rewriting their historical reports or invalidating their prototype evidence.

### UX-001 amendment

UX-001's Personal Monitoring and PWA requirements now mean online-first installed-web-app behavior. The next-generation information architecture must include an install and notification education path, an explicit Monitor settings surface, permission-state troubleshooting, recent notification history, public location selection and privacy/deletion language. Its offline/degraded-state requirement is narrowed to honest network failure handling and static shell resilience; it does not require offline coastal data.

UX-001 remains a design research checkpoint. Physical iPhone safe-area, Home Screen, Lock Screen, notification and VoiceOver behavior remain manual gates.

### UX-002 amendment

UX-002 prototypes must represent the full notification journey, not only a local monitor preview:

- Install prompt/help state.
- Permission not yet requested.
- Permission granted.
- Permission denied or blocked by browser/OS settings.
- Subscription registered.
- Subscription expired or removed.
- Preference editing and confirmation.
- Quiet-hours and critical-hazard explanation.
- Test-notification result.
- Recent event history and deep-link destination.

The prototype may use deterministic fixtures, but it must label them as design fixtures and must not enroll a real subscription or send a live notification. No notification UI may imply that an unqualified scientific scenario is operational.

## 7. Engineering requirements

The frontend remains a static GitHub Pages artifact. Dynamic notification capabilities belong to a separately protected backend boundary. The browser must never receive VAPID private keys, backend credentials, subscriber lists, delivery logs or raw private subscription records.

The service worker is intentionally small. It may cache versioned static assets required for installation and startup, register push handling, display notifications immediately, maintain a best-effort badge, and process notification clicks. It must not become an offline coastal-data database. Every notification click must deep-link to a stable SacoCast route and allow the page to re-fetch current data before presenting a current-state conclusion.

The backend must support secure enrollment, preferences, event evaluation, location filtering, severity filtering, event lifecycle, deduplication, escalation/de-escalation, cooldowns, retries, expired-subscription removal, delivery logging, failure detection and secret management. It must operate while the frontend is closed.

Scientific gates are independent of notification transport. A failed NOAA, NWS, NDBC, NHC, USGS, UNE or model source must degrade only the notification classes that depend on it. Missing, stale, malformed, conflicting or datum-incompatible inputs must fail closed for that class, preserve the last known lifecycle state without manufacturing an ending, and surface operational diagnostics privately.

## 8. Acceptance boundary

The final release may not claim completion from browser emulation alone. Physical owner-assisted testing remains required for:

1. Home Screen installation on a physical iPhone.
2. Standalone launch without Safari browser controls.
3. User-initiated permission and enrollment.
4. Delivery while the app is closed.
5. Delivery while the iPhone is locked.
6. Notification tap opening the relevant SacoCast content.
7. Preference changes and disable/delete behavior.
8. Test notification after a later deployment.

The release record must separate automated evidence, desktop/mobile browser evidence, physical-device evidence and any owner-assisted steps still outstanding.

