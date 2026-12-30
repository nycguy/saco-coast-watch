# SacoCast software development approach: deterministic, repository-first execution

Version 2.5.1 | Consolidated deterministic-control-plane standard with owner-approved manual admission exception | 2026-12-30 ET

## Authority and scope

GitHub is the durable control plane for SacoCast assignments, decisions, dependencies, accepted evidence and recovery. The canonical coordination ref is `ops/project-coordination`; its register is `docs/coordination/PROJECT-REGISTER.json`. The coordination branch is documentation-only and must not be merged wholesale or deployed.

This version consolidates the prior v2.4 rules and the December 18 evidence-based engineering amendment. It preserves all existing scientific, security, cost, reviewer, device, release and production gates. A documentation update does not authorize a provider, host, workflow, subscription, credential, production or release change.

## The enforcement boundary

Every requirement must be classified before an assignment is admitted.

### Discretionary model guidance

Prompts, `AGENTS.md`, scoped rules, skills, task descriptions and reviewer instructions give an agent context and preferences. They are useful, but the model may misunderstand, omit or reinterpret them. They may not be the only control for:

- production, Worker/D1, schedule, subscriber or notification changes;
- credential access, secret handling or external data transfer;
- spending, paid APIs, paid runners or quota exhaustion;
- branch ownership, worktree isolation or merge authority;
- assignment admission, dependency satisfaction, retry or recovery;
- test completion, independent acceptance or release readiness.

Keep `AGENTS.md` concise. It should contain only repository facts, commands, durable decisions and repeated gotchas that an agent cannot reliably infer. Put reusable procedures in task-specific skills. Scope rules to the smallest relevant path. Side-effectful skills must require explicit authorization. Do not turn a large project plan into startup context.

### Deterministic enforcement

The controller, repository policy and execution environment must enforce non-negotiable outcomes. The minimum deterministic boundary is:

- immutable assignment ID, scope revision, baseline and acceptance contract;
- append-only event journal with idempotency keys and fenced writer epochs;
- dependency and writer-lane checks before admission;
- worktree creation and path ownership outside the model;
- allowlisted tools, repositories, paths and network destinations;
- deny-by-default secret and credential boundaries;
- included-only budget and turn/time limits;
- pause, emergency stop and lease-expiry behavior;
- reconciliation of an ambiguous external submission before any retry;
- executable tests, artifact checks and functional application validation;
- independent reviewer identity, permissions, context and exact artifact binding;
- branch protection, merge approval and production release gates.

A prompt can request these checks. Only deterministic software, repository policy or an explicitly authorized human decision can enforce them.

## Roles and lanes

- Coordinating Chat maintains the roadmap, publishes assignments, reconciles evidence and identifies the next eligible work. It does not pretend to launch sessions or replace a reviewer.
- Codex is the primary engineering executor for implementation, integration, security and deterministic tests.
- ChatGPT Work is used for research, authoritative data acquisition, GIS, numerical validation and implementation-ready contracts.
- A separate reviewer receives a fresh context, exact scope and restricted permissions. It must not be the implementer, a helper within the implementation session or a reviewer that can silently edit the candidate.
- The owner decides product direction, sensitive external actions, account provisioning, charges, physical-device acceptance and explicitly gated release actions.
- A deterministic controller, once qualified, evaluates readiness and dispatches successors. Until that controller is qualified, the existing owner-mediated workflow remains in force.

Product, science, orchestration and monitoring are separate lanes. A blocked orchestration experiment must not idle an independently eligible product or science assignment. No lane may write another lane's branch or artifacts without a registered handoff.

## Event-driven execution contract

Conversation is not a queue. A successor is created from a durable event and a verified repository record, not from a person copying a completion message into a new prompt.

The required lifecycle is:

`proposed -> scoped -> review-cleared -> eligible -> intent-recorded -> admitted -> running -> terminal-evidence -> independently-accepted -> successor-eligible`

Failure, hold, unknown, paused and stopped are first-class states. They do not automatically advance the graph.

Each admission is keyed by:

`project / task ID / scope revision / attempt / writer lane / provider idempotency key`

The controller must:

1. read the current assignment and register ref;
2. verify baseline, allowed paths, dependencies, review, model, included usage, cost, writer lane and stop state;
3. write an admission intent before any external submission;
4. submit exactly once or use a provider-supported idempotency key;
5. persist the provider receipt and correlate task, scope, baseline and intent;
6. reconcile a timeout or lost response against the original provider identity;
7. quarantine an unresolved admission as `admission_unknown`;
8. accept only immutable evidence bound to the admitted scope and artifact;
9. dispatch a registered successor only after independent acceptance.

Lease expiry is not permission to resubmit. A missing callback is not proof that a provider task never started. A GitHub commit is evidence of repository state, not proof of an external provider transaction.

The controller must emit machine-readable events and a human-readable audit projection. GitHub remains authoritative for task intent, accepted decisions and evidence links; private provider receipts, sensitive prompts and credentials remain in approved private storage.

## Assignments, context and parallelism

Publish the full assignment in GitHub before admission. It must identify objective, exact baseline, allowed writes, non-goals, dependencies, cost and security boundaries, executable acceptance criteria, required evidence, reviewer route, stop conditions and next action. A short launch prompt may point to that assignment but is never the specification.

Use one fresh context per materially independent assignment. Resume the same assignment from its latest checkpoint; do not create a duplicate because a session appears quiet. Parallel engineering work must use separate Git worktrees created by the controller or executor wrapper, with an explicit branch and path ownership record. No two writers may share a worktree or mutable output path.

Use concise root `AGENTS.md` files and reusable skills for procedures such as recovery, browser validation, security review and release preparation. A skill describes how to perform a task; it does not grant permission to perform side effects. Path-scoped instructions should load only for the relevant code.

## Manual admission for low-risk isolated assignments (owner decision 2026-12-30)

Until the autonomous controller is qualified, the owner may explicitly authorize a manual admission route for a bounded, nonproduction, low-risk assignment. UNE-002 is the first authorized application. This is a narrow amendment to admission mechanics, not a release, authority, provider, or scientific-policy change. The automated-control-plane requirements above remain mandatory for automatic dispatch, unattended orchestration/live trials, security-sensitive, production or privileged assignments. Do not claim automation trial credit or provider verification from manual evidence.

Manual admission requires:
- an immutable GitHub assignment, exact current baseline, dependencies, permitted paths, bounded acceptance contract and owner authorization; reuse an independent scope review that found the material scope adequate and held solely on the superseded automation admission requirements, if the substantive scope/rights/security/testing contract has not changed. Otherwise require fresh independent scope review before execution. Preserve original HOLD verdict and explain precisely why it no longer blocks the manual route.
- one owner-designated existing session and an isolated, verified branch/worktree with exclusive documented path ownership. Owner/session confirms no concurrent writer for that branch/path; inspect remote HEAD and fail closed on unexpected change or competing activity. Record a manual assignment/session identification and admission intent before task writes. No fabricated provider receipt, fence, or programmatic attestation. Do not start duplicates.
- actual designated model and included-only/no-paid-fallback usage verified using provider UI or explicit owner confirmation when programmatic telemetry is unavailable; note evidence source, unavailable fields and reasoning effort if visible. No paid fallback or new spending. If the owner cannot verify model or included use, pause for the narrow missing confirmation.
- existing deterministic acceptance tests, artifact evidence, restricted independent result review, rights and privacy safeguards, no production/app/workflow/security changes beyond separately authorized scope. Stop on unexpected branch/path conflict, permission or budget uncertainty, or a material scope change. Record terminal evidence and reconcile through GitHub.
- provider-native receipts and controller-fenced leases are not admission prerequisites for this narrow manual route; record them as unavailable, not passed. No change to the autonomous requirements for D1/E1/F1/H1, successor dispatch, retries or recovery.

The distinction between manual admission and automated admission must be explicit in the register. Broader framework reconciliation and simplification are a separate future review; do not defer independently eligible product work merely because the orchestration prototype remains unqualified.

## Acceptance and evidence

Acceptance criteria must be executable wherever technically possible. Each criterion has a command, fixture or deterministic observation, expected result, artifact path, artifact hash or immutable commit and reviewer disposition. “Tests passed” without commands and output is not evidence.

For application work, acceptance includes functional validation of the assembled application, not just compilation or unit tests:

- deterministic unit, regression, integration and security tests;
- build and assembled deployment-artifact verification;
- missing, stale, malformed and boundary data cases;
- browser smoke, rendered UI, accessibility and desktop/mobile checks for UI changes;
- actual route, asset, manifest, icon, data and API reachability checks;
- production verification after an authorized deployment;
- physical iPhone acceptance where the release gate requires it.

For orchestration work, acceptance additionally proves state transitions, duplicate suppression, crash and restart recovery, dependency isolation, pause/stop behavior, secret non-disclosure, budget enforcement, reviewer independence and evidence integrity. Offline fixtures can qualify deterministic code paths but never receive live-provider or 20-transition trial credit.

The reviewer publishes a verdict against the exact candidate commit and acceptance contract. The implementer cannot self-accept. The owner approves only the decisions reserved to the owner. No status is called fixed, complete, deployed or working without applicable evidence.

## Security, cost and production controls

Security and cost are properties of the harness and repository, not aspirations in a prompt. Use least-privilege credentials, deny-by-default tool and path access, secret redaction, isolated worktrees, private provider receipts, bounded retries, included-only usage and explicit spend ceilings. A missing or failed security check blocks the transition when the check is mandatory. Do not copy tokens, device codes or auth files between hosts or publish private provider IDs.

No additional spending, paid API, paid runner, new account, new host, production deployment, Worker/D1 mutation, schedule, subscriber, notification or acceptance-cohort change is authorized by this standard. Existing approved work may continue only within its registered scope. Production release still requires the existing independent review, GitHub Actions completion, assembled-artifact verification, live verification and owner approval.

## Models and reasoning effort

Use the designated SacoCast model routes when they are available and actually verified: GPT-5.6 Luna for Codex and Work, and GPT-6.2 for coordinating Chat and the default independent regular-Chat review. Record requested model, observed model and reasoning effort separately. Unknown effort is not a failure by itself. Agents may choose reasoning effort autonomously within the available supported setting; effort preference never overrides model identity, usage tier, scope, reviewer independence, security or release gates. Do not purchase credits or use a paid fallback.

## Capability benchmark and current disposition

Anthropic’s Claude Code best-practices guidance is a useful architectural benchmark because it explicitly separates non-deterministic instructions from deterministic hooks, deny rules and managed settings; recommends short instruction files and reusable skills; asks agents to run pass/fail checks and provide evidence; uses restricted fresh reviewers; supports event or scheduled starts; and isolates parallel work with Git worktrees. Those ideas are adopted as control-plane requirements here, without adopting Claude Code or changing providers.

Current Symphony evidence is narrower:

- Demonstrated: pinned upstream inspection, a durable D1 SQLite kernel, intent/receipt correlation, dependency and writer-lane logic, pause/stop state, offline subprocess/JSONL fixture testing, and one historical automatic successor in a separate bounded pilot.
- Not demonstrated: a restartable Symphony host, authenticated native provider adapter, real event-driven successor dispatch, provider-side idempotency, crash recovery after a real external admission, automated worktree provisioning, external budget/secret/production enforcement, fresh restricted reviewer execution, or a live no-owner transition chain.
- Therefore: Symphony is an implementation candidate and migration target, not an accepted autonomous control plane. E1 remains held at the native/live gate, H1 remains under corrective security/package review, and F1 has no trial credit.

## Native Codex and Claude Code evaluation

Native Codex capabilities may reduce custom orchestration if the account and route are verified without additional cost. The relevant candidates are `codex exec` with structured JSON output and resume, the Codex app-server lifecycle/event interface, the official Codex SDK for programmatic start/resume/streaming, and the Codex GitHub Action for bounded CI work. These are adapters or execution surfaces, not permission to use a paid API or to infer subscription-native Chat/Work equivalence. Qualify one route at a time and keep the controller provider-neutral.

Claude Code is a credible alternative execution engine for a future comparison because its documented hooks, deny rules, sandbox, effort control, fresh read-only subagents, `claude -p` JSON/stream output, scheduled/event starts and worktrees map well to the requirements above. Its documented unattended workflow still needs an external SacoCast controller for GitHub authority, dependency state, provider admission ambiguity, cost policy, reviewer provenance and production restrictions. No Claude provider change, account, API, host or spend is approved by this document.

## Priority order

1. Preserve and independently re-review the accepted D1 kernel; do not duplicate it.
2. Complete H1 reproducible security/package closure or publish a precise blocker.
3. Define and test the provider-neutral event and evidence contract.
4. Qualify one native Codex adapter or Symphony adapter with real receipts, beginning with read-only and no-production scope.
5. Add deterministic worktree, permissions, budget, reviewer and functional-application gates.
6. Run the measured E1/F1 transitions only after their existing independent gates clear.
7. Keep application and science work moving on their own registered lanes.

## Existing safeguards retained

The online-first iPhone PWA requirement remains authoritative: Home Screen installation, standalone branding and configurable Web Push are required; offline data, maps and synchronization are not. Scientific provenance, authoritative free sources, threshold definitions, data freshness and uncertainty rules remain unchanged. The pinned engineering-recovery and SacoCast campaign-recovery skills remain mandatory.