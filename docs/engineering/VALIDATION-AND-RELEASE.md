# Validation, testing, and release

## Validation layers

1. Deterministic unit and parser tests: schemas, units, missing/stale/malformed data, timezones, identity, scientific calculations, and boundary conditions.
2. Integration and artifact checks: assembly, references, manifests, hashes, payload caps, product isolation, optional-source degradation, and publication coherence.
3. Local browser checks: pinned Playwright Chromium, responsive widths 320/375/390/430/768/1440, accessibility smoke, map/tide/briefing/intelligence/EastCast/alerts/push flows.
4. Hosted validation: only a narrowly scoped, read-only or validation-only path for external HTTPS, map tiles, real screenshots, and live read-only checks. Inspect workflow triggers, permissions, conditions, and deployment dependencies before dispatch.

The managed cloud Chromium certificate limitation is an environment constraint. Do not disable TLS verification, ignore certificate errors, or substitute curl for browser evidence. A blocked external browser stage is recorded as blocked, not passed.

## Workflow policy

Use standard `ubuntu-24.04` runners, pinned action versions, path filtering, bounded timeouts, concurrency, bounded retries, and no unnecessary fan-out. Routine data delivery is independent of Pages application deployment. Worker/D1 releases are manual, guarded, additive, and preflighted. Do not merge workflow changes into `main` during development without owner authorization.

The development-only `forecast-archive-validation.yml` workflow is the approved narrow hosted path for archive acquisition: pull-request or manual dispatch only, contents read-only, one bounded NWS capture, short-lived validation artifact, and no Pages/Worker/D1/data-publication/notification permissions. It is not a production scheduler and must not be copied into `main` as one.

## Release gate

Before an authorized release: reconcile against current `main`; inspect the operational cohort and all failed/missing/cancelled samples; run `bash scripts/validate-local.sh`; build and inspect the assembled artifact; verify immutable publication and SHA-256 coherence; perform independent live read-only verification; then use the existing guarded workflow. M6 requires applicable integrated/browser/artifact evidence. M7 additionally requires durable evidence and release/rollback procedures. M8 requires deployed independent verification and is outside this campaign.

## Rollback

Stop the new release, restore the last-known-good whole application/data publication by immutable reference, verify its hashes and coherence, and independently verify the live URL. Never mix datasets from different publications. Worker/D1 rollback follows its separate guarded procedure; subscriber records and notification identity are protected.
