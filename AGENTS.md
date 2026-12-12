# SacoCast repository guidance

`nycguy/saco-coast-watch` is the single source of truth for SacoCast application, Worker, migration, test, and deployment code. Do not develop in or mirror from `nycguy-apps/SacoCast-source`.

At session start, read `PROJECT_STATE.json` and compare its `code_sha` with Git HEAD and pending changes. The pinned repository-local recovery instructions are in `.agents/skills/engineering-recovery/SKILL.md`; `.engineering/PIN.json` records their reviewed framework revision. A stale checkpoint is a prompt to inspect intervening commits, not permission to reset them.

## Repository-first campaign workflow

For new or resumed SacoCast assignments, fetch the latest `ops/project-coordination` branch and read `docs/coordination/PROJECT-REGISTER.json`, `docs/coordination/README.md` and `docs/coordination/SOFTWARE-DEVELOPMENT-APPROACH.md` before acting. Read the registered full assignment by its explicit ref/path; a short launch prompt identifies the task, not its complete scope. Respect assigned branches, separate Work research and Codex engineering, preserve original task IDs, avoid duplicate sessions, publish verified tested checkpoints and recover from Git rather than chat history. The coordination branch is documentation-only, not a release branch. Follow the [SacoCast campaign recovery companion skill](https://github.com/nycguy/saco-coast-watch/blob/main/.agents/skills/sacocast-campaign-recovery/SKILL.md) alongside the pinned recovery skill. This workflow does not relax any production, cost or validation guardrail.

## Cost and CI guardrail

SacoCast should remain operable with $0 recurring development, CI, deployment, and API cost unless the user explicitly approves otherwise. This public repository may use standard GitHub-hosted runners. Do not use paid or larger runners, unnecessary fan-out, duplicate test runs, paid services, or paid APIs. Do not recreate a private-source mirror for deployment or testing. Any production Worker/D1 release must be manually dispatched after local validation and pass its read-only live preflight. Keep public data refresh schedules that the product relies on. No production release may print or commit secret values.

## Local validation

Run `bash scripts/validate-local.sh` before committing. It runs all Python and Node tests, syntax checks, assembles and verifies the deployable site artifact, then runs Playwright's bundled headless Chromium desktop/mobile map, tide/briefing/header-weather, EastCast, and mocked Web Push enrollment browser suites sequentially. Install pinned browser dependencies with `python3 -m pip install -r tests/requirements-browser.txt` and `python3 -m playwright install chromium`. Do not substitute a machine-installed browser by searching PATH; the shared launcher records browser version/path and enforces a bounded startup timeout.

Never run the production delivery smoke test without an explicit owner-controlled browser/session; it sends a single test notification to that enrolled device and removes its temporary subscription on cleanup.
