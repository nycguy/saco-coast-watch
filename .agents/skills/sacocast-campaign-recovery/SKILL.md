---
name: sacocast-campaign-recovery
description: Resume registered SacoCast Work or Codex campaigns from verified GitHub assignment and checkpoint records.
---

# SacoCast repository-first recovery

This is a SacoCast-specific companion to the pinned engineering-recovery skill, not a replacement for the framework. Read and follow both; preserve existing test, cost, scientific and production safeguards.

1. Fetch the latest remote ops/project-coordination ref, not a stale checkout. Read docs/coordination/PROJECT-REGISTER.json, README.md and SOFTWARE-DEVELOPMENT-APPROACH.md from that ref. For Git, use git fetch origin ops/project-coordination and git show FETCH_HEAD:docs/coordination/PROJECT-REGISTER.json; connector reads with explicit ref also qualify.
2. Identify the registered task ID, environment, assignment ref/path, target branch and baseline. Read the full Markdown assignment from its registered ref. A short launch prompt is a pointer, not the full specification. A resumed session is the same assignment; do not duplicate an active or completed session. Do not infer session state from branch timestamps.
3. Fetch the actual assigned branch and inspect its HEAD, AGENTS.md, PROJECT_STATE.json where present, git status, recent commits, owner report, resume record, dependency evidence and applicable release gates. Never reset intervening work. Create the assigned branch from a verified baseline only if absent and authorized.
4. Continue the exact next independently executable action. Work owns science/data/rights and incremental contracts; Codex owns integration, engineering and qualification. Respect distinct branch ownership and original task IDs, including under umbrella campaigns. Do not repeat verified data acquisition or tests without a reason. If a dependency is blocked, preserve the feature gate and proceed with independent scope.
5. After coherent tested milestones and before context exhaustion, publish code/evidence and a compact resume record with task ID, exact branch/code SHA, test commands and results/skips, achieved/open acceptance, artifact retrieval verification, blockers and next action. Follow the pinned recovery skill's code-then-checkpoint commit convention where applicable. Verify remote retrieval. Mark unpublished local work explicitly. Protect restricted data, credentials and private identifiers.
6. Reconcile the register only from fresh evidence and current blob SHA, preserving concurrent edits and the coordinator's single-writer preference. Report per original task as well as umbrella progress. Do not claim dispatch, completion, deployment or physical device acceptance without applicable evidence.
7. Use the original short task launch prompt to resume; no manual transfer of chat history is required. If GitHub access fails, report the exact blocker and preserve a local unpublished checkpoint, not a purported remote result.

No production deployment, subscriber or Worker/D1 changes, operational schedule changes, new charges or scientific gate overrides are authorized by this skill. Separately authorized release requires the existing testing, GitHub Actions and live production verification procedures.
