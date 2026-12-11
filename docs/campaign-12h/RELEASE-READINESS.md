# Campaign release readiness

## Current status

Not release-ready. The campaign branch is development-only and the production
72-hour acceptance cohort remains protected. Sprint 1 and Sprint 2A evidence is
inherited; the source-aware coastal-intelligence package and WP1–WP4
development packages are ready for integration review, but the campaign
remains development-only.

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

## Rollback

Use the last approved main/release commit and its assembled artifact. Do not
rewrite history, delete evidence or reset the operational validation cohort.
