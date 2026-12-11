# Campaign release readiness

## Current status

Not release-ready. The campaign branch is development-only and the production
72-hour acceptance cohort remains protected. Sprint 1 and Sprint 2A evidence is
inherited; the source-aware coastal-intelligence package and WP1–WP4
development packages through WP9 and the resource guard passed isolated
validation, but the campaign remains development-only.

## Required before any release

- Complete relevant package tests and full `bash scripts/validate-local.sh`.
- Validate assembled artifact, manifest, hashes and data-delivery contract.
- Review desktop/mobile screenshots and accessibility evidence.
- Run independent challenge review and remediate findings.
- Confirm operational acceptance has passed after the recorded earliest time.
- Obtain separate owner authorization for merge/deploy.
- Verify no scheduler, Cloudflare, subscriber, notification or monitoring
  changes were introduced.
- Confirm $0 recurring-cost guardrails.

## WP9 qualification evidence

- `239` Python tests and `255` Node/Worker/alert tests passed.
- Syntax checks, assembled artifact verification, map, tide/briefing, weather
  alerts, Camp Ellis, coastal intelligence, EastCast, push UI and six-width
  location/marine browser suites passed.
- The candidate introduced no schedule, Worker, D1, Cloudflare, subscriber or
  notification mutation in the challenge review. Its source-aware publication
  workflow additions remain a candidate release change and must be reviewed
  after acceptance.
- Browser evidence is Playwright-managed Chromium at simulated mobile widths;
  it is not physical iPhone Safari, PWA safe-area or VoiceOver evidence.

## Exact post-acceptance release procedure

1. Independently verify the recorded cohort against all owner acceptance
   criteria and confirm the production baseline has not moved unexpectedly.
2. Obtain explicit owner authorization to merge this branch after review of the
   source-aware publication workflow addition and the remaining manual device
   checks.
3. Reconcile the candidate with the then-current main branch and rerun the
   complete local suite and assembled-artifact checks.
4. Merge/deploy only through the approved release workflow; monitor GitHub
   Actions to completion without changing the validation evidence.
5. Verify the immutable assembled artifact, live desktop/mobile behavior,
   source freshness, independent data delivery and unchanged Worker/alert
   health. Record the resulting SHA and rollback artifact.

## Rollback

Use the last approved main/release commit and its assembled artifact. Do not
rewrite history, delete evidence or reset the operational validation cohort.
