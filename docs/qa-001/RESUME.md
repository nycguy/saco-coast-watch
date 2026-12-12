# QA 001 resume record

Resume from branch `research/coastal-platform-release-qualification` at the next commit after the QA-001 checkpoint. Read the current `ops/project-coordination` register and refresh ENG-006, UX-004, LIVE-001 and GIS-005 heads before changing the harness.

Current status: release blocked. The harness is reusable and the deterministic suites pass. Recheck the JSON evidence after any artifact or workflow change; do not convert the existing P1 findings into an acceptance claim.

Next executable work:

1. Keep the QA harness independent of product modules.
2. Resolve and regression-test the location ID mapping.
3. Implement and test a bounded offline shell/data cache or remove the offline PWA claim.
4. Qualify the EastCast Leaflet dependency and a local/vector fallback.
5. Pin workflow action SHAs and rerun the security probe.
6. Re-run all browser widths, keyboard, text zoom, reduced motion, accessibility, performance and failure-injection gates.

No production, main, Worker/D1, schedule, subscriber, notification or deployment changes are authorized by this record.

