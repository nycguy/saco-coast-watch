# SacoCast repository guidance

This file is the mandatory engineering entry point. Read it, `PROJECT_STATE.json`, the exact Git branch/HEAD, and `.agents/skills/engineering-recovery/SKILL.md` before changing code. The reviewed framework pin is in `.engineering/PIN.json`; a stale checkpoint requires inspection, never a reset.

`nycguy/saco-coast-watch` is the only authorized source for SacoCast application, Worker, migration, test, and deployment code. Never develop from or mirror `nycguy-apps/SacoCast-source`.

## Branches and production safety

- `main` is the established production application. Keep its URL, branding, users, subscriptions, schedules, data delivery, Worker/D1 services, and history intact.
- `implementation/sacocast-12h-campaign-2` is the inherited cumulative next-generation lineage; Campaign III continues from its verified HEAD on `implementation/coastal-platform-campaign-3`. Keep experimental product work on the active campaign branch and do not merge or deploy it without explicit owner authorization.
- The protected acceptance cohort (operational-acceptance cohort) is independent evidence; do not reset, shorten, invalidate, or interpret it as passed before its recorded completion and owner review.
- Treat `research/*`, `ops-validation`, `coastal-history`, and `data-delivery` as evidence or operational stores with their existing procedures.
- Never reset or discard prior campaign work. Do not change production data, subscriber records, notifications, schedules, D1, or Worker state from a development session.
- Preserve immutable publications, SHA-256 verification, atomic activation, whole-publication last-known-good recovery, and explicit degraded fallback.

## Scientific and product guardrails

Missing data is unavailable, not zero hazard. Preserve source identity, geographic applicability, units, datum, issue/valid/retrieved times, freshness, uncertainty, and role. Distinguish observations, predictions, official forecasts, model guidance, derived estimates, experiments, and reports. Portland thresholds (12/13/14 ft MLLW) apply only to the Portland gauge. Do not claim beach exposure, runup, inundation, compound flooding, forecast accuracy, or wave transformation without evidence.

Keep SacoCast separate from the working-designation `Coastal Intelligence Platform`. Do not permanently rename products, create production infrastructure, buy domains, or migrate services. Prefer shared versioned data contracts and isolated local artifacts over duplication.

## Cost, security, and CI guardrails

Maintain a strict $0 recurring-cost target. Use standard free GitHub-hosted runners, bounded requests/bytes/retention, immutable dependency versions, path filtering, concurrency, cancellation, and no paid services or larger runners. Never print or commit secrets. Production Worker/D1 releases are guarded manual workflows with read-only preflight. Data refresh must not imply a Pages deployment.

## Validation and evidence

Run `bash scripts/validate-local.sh` before a coherent checkpoint. It covers Python/Node tests, syntax, artifact assembly/verification, and pinned Playwright suites; install only the pinned browser dependencies from `tests/requirements-browser.txt`. The managed Chromium certificate limitation is documented in `docs/engineering/ENVIRONMENT.md`: do not disable TLS checks or claim external browser validation from curl. Use deterministic/local checks here and safe hosted validation for external HTTPS, map tiles, screenshots, and live read-only checks.

Record durable evidence under `docs/` and keep maturity honest: M6 requires applicable integrated/browser/artifact evidence, M7 requires release procedures and durable evidence, and M8 is deployed independent verification. Never run the production delivery smoke test without explicit owner-controlled authorization; it sends a real test notification.

## Session recovery and change protocol

Use the repository's pinned engineering-recovery skill and discover relevant framework skills before specialized work. Inspect actual code, tests, workflows, history, and deployment evidence instead of relying on reports. After a coherent tested implementation, commit the implementation, then update the campaign checkpoint/state in a second commit. Push development checkpoints when authorized; never claim an unpublished result is durable. End each session with exact baseline/final SHAs, tests, limitations, release restrictions, and the next executable task.

The detailed governance map is in `docs/engineering/README.md`.
