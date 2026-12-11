# Governance and product-separation checkpoint

Date: 2026-12-11

Implementation checkpoint: `f850243ff8e698c5481afae4490e5ed8871954de`

## Delivered

- Replaced the short `AGENTS.md` with a mandatory recovery, production-safety, scientific-integrity, zero-cost, validation, and checkpoint protocol.
- Added `docs/engineering/` governance documents covering instruction precedence, architecture, shared data, science, validation/release, environment limits, security, and resource budgets.
- Added ADR-001 comparing repository/product separation options and selecting a reversible one-repository, separate-artifact/configuration foundation.
- Added `data/products/v1.json` as a development-only manifest for established SacoCast and the internal working designation Coastal Intelligence Platform. The second product has no production target.
- Added a manifest validator and regression tests for duplicate IDs, reserved names, protected production resources, required shared contracts, and non-production release boundaries.
- Added a validation-only hosted archive workflow with read-only contents permission, pull-request/manual triggers, a bounded NWS capture, and one-day artifact retention; it has no production deployment or notification capability.

## Validation

- `python3 scripts/validate_product_manifest.py`: passed.
- Focused governance/product tests: 7 passed.
- `PLAYWRIGHT_BROWSERS_PATH=/tmp/saco-playwright bash scripts/validate-local.sh`: passed.
- Full local result: 268 Python tests, 256 Node tests, syntax checks, artifact verification, and pinned Playwright Chromium browser suites passed. Browser coverage included map, tide/briefing, responsive/accessibility at 320/375/390/430/768/1440, weather alerts, Camp Ellis, coastal intelligence, EastCast, push UI, and location/marine flows.
- This is development-branch evidence only. It is not physical iPhone Safari, VoiceOver, external hosted validation, or production qualification.

## Protection review

No production Pages, Worker, D1, schedule, subscriber, notification, `main`, acceptance-cohort, or durable operational-data change was made. The product manifest is not copied into the production artifact and does not create a deployment target.

## Open limits

The 72-hour operational acceptance cohort remains protected and collecting. Continuous forecast archival, a sufficient real forecast/observation cohort, physical-device accessibility, and independent external scientific review remain below release qualification.
