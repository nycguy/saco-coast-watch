# ENG-007 security and privacy review

## Frontend boundary

- No VAPID private key, backend credential, raw subscription endpoint, device bearer token, subscriber list or delivery log is present in the platform artifact.
- Monitor preferences and local rehearsal history are stored only in browser `localStorage` under the isolated `cip:` namespace. They contain public location IDs and configuration, not addresses or device coordinates.
- Notification permission is requested only from the explicit Monitor button. Boot registers the minimal service worker but never calls the permission API.
- Notification click destinations are constrained to the service-worker registration scope and carry `freshDataRequired: true`; the page re-fetches current publication data before rendering current conclusions.
- Payload title/body lengths, event IDs, notification kinds and application identity are bounded and validated. Off-scope URLs are rejected.

## Scientific safety

- Portland 12.0/13.0/14.0 ft MLLW thresholds remain named as Portland station 8418150 thresholds and are not promoted to a beach, property, road or Camp Ellis threshold.
- Research-only, unavailable and stale event inputs fail closed in the notification event contract.
- Wave, flood, splashover, road, property and infrastructure scenarios remain excluded from the qualified notification categories.
- Existing source roles, retrieval times, missingness, LKG labeling and provenance contracts remain intact.

## Operational safety

No production resources were contacted for mutation. No Worker/D1 migration, VAPID change, subscriber change, schedule, notification delivery, GitHub Pages deployment or acceptance-cohort change occurred.
