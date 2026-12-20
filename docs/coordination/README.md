# SacoCast cross-environment coordination protocol

Canonical coordination branch: `ops/project-coordination`.
Canonical register: `docs/coordination/PROJECT-REGISTER.json`.

This is a documentation-only coordination branch. Do not merge it to main or deploy it. Existing task branches retain their own engineering records and evidence. This register indexes them; it does not replace them.

## Repository-first development method

The [software development approach, version 2.5](SOFTWARE-DEVELOPMENT-APPROACH.md) is the governing execution workflow for new and resumed assignments. Publish full requirements in GitHub before dispatch; use short launch prompts and recover from verified branch checkpoints rather than chat history. Consolidate compatible research into Work and engineering into Codex, with distinct branch ownership, incremental handoffs and original task IDs retained. Do not start a second session for the same work. Existing assignments continue under their current scope and gates; apply this method at the next checkpoint or resume.

## Owner-authorized adaptive reasoning decision

Owner decision, 2026-12-18 ET: reasoning effort is adaptive, not an admission or acceptance gate. GPT-5.6 Luna remains required for Codex and Work; GPT-6.2 remains required for regular Chat planning and independent review. High is preferred for difficult engineering, science and review when available and appropriate; automatic/default or another supported effort is permitted. Record observed effort when available, otherwise record unknown; neither a different effort nor missing effort telemetry alone is a HOLD. Verify actual required model, authorized environment, Standard included usage (no paid fallback), session identity, independent review, scope, writer and all other existing gates. This prospective amendment supersedes conflicting fixed-effort clauses in earlier pinned assignments, preflights, test plans and register notes for new/resumed autonomous work and its independent reviews; preserve historical evidence and do not retroactively count or relabel prior trials. No model substitution, reviewer substitution, new dispatch authority, hosting, spend or production permission is granted.

See [Software Development Approach v2.4](SOFTWARE-DEVELOPMENT-APPROACH.md) and the register decision `REASONING-EFFORT-2026-12-18`. Historical pinned evidence remains unchanged; follow the current policy on every autonomous admission/resume.

## Owner-authorized online-first PWA decision

The requirements in [PRODUCT-REQUIREMENTS-ONLINE-FIRST-PWA.md](PRODUCT-REQUIREMENTS-ONLINE-FIRST-PWA.md) supersede any earlier offline-first interpretation for the next-generation platform. SacoCast is online-first: Home Screen installation, standalone launch and configurable Web Push are required; offline coastal data, offline maps and synchronization are not. The requirements amendment applies to UX-001/UX-002 and later assignments without rewriting their historical reports.

NOTIFY-001 records the architecture research and recommended zero-recurring-cost target. Its implementation and physical-device acceptance assignments remain separately gated. This branch does not authorize production deployment, Worker/D1 mutation, subscriber changes, VAPID changes, schedules or live notifications.

## Every session

1. Read the latest register by fetching the coordination branch, not a stale local copy. Read the relevant task's branch HEAD, AGENTS.md, PROJECT_STATE.json and exact evidence/report files. Inspect dependencies and production restrictions before acting.
2. Identify the task by ID. If not identified, select only an explicitly authorized ready task. Do not assume another session has ended, or infer completion from elapsed time. If the task is already evidenced as complete, report that fact rather than repeating it.
3. Work only on the assigned branch. Keep tests, artifacts, maturity, source evidence and limitations in the existing task-specific records. Publish coherent checkpoints, and record actual commit SHA, test scope, artifact accessibility, blockers and the next executable step. A raw artifact is not durable until independently retrievable and checksum verified.
4. On completion, push a final owner report and resume record to the task branch. Include task ID in the report and commit message. If work is blocked, publish a blocked checkpoint with the exact error and next step if the branch is writable.
5. The coordinating Chat session refreshes the register from GitHub branch HEADs and actual reports. It must not ask the owner to relay a report that is available in GitHub. If the report is absent, distinguish unpublished/unobservable from failed or completed. Do not infer a session's runtime or state from a branch timestamp.
6. Prefer independent task-specific evidence and one coordinator updating this index to avoid simultaneous edits. When updating this file or register, fetch latest blob/version first; reconcile conflicting changes, never overwrite other tasks silently.

## Data handoffs

Private scientific archives belong in the owner's private Drive. Use the qualified connector materialization procedure in the shared-data-infrastructure branch. For larger files, use a verified supported larger-file mechanism or verified bounded chunks no larger than 20 MiB (the established INFRA-004 procedure), with ordered chunk hashes and full archive hash. Large transfers remain unqualified until independently demonstrated. Do not publish private provider credentials, temporary signed URLs, or restricted data. Keep private identifiers in access-controlled records. Public GitHub may contain only permission-cleared code, manifests without sensitive details, and eligible compact derived products.

## Status semantics

- ready_not_dispatched: prerequisites satisfied; task has not been launched by owner or authorized execution environment.
- collecting_not_accepted: independent monitoring in progress; acceptance is not established.
- checkpoint_completed_partial_scope: reported tested checkpoint exists; remaining scope or scientific gates are explicit.
- research_checkpoint_completed_artifacts_unavailable: report and software exist but cited archive bytes are not accessible.
- compact_artifact_qualified: specified compact private file transfer independently demonstrated; does not qualify larger files.
- blocked_not_dispatched: prerequisite missing; do not rerun blindly.
- completed: all specified acceptance criteria met with evidence; deployment only if explicitly authorized.
- unknown/unpublished: no verified new evidence; not equivalent to failure.

## Boundaries

This protocol does not provide a platform-level view of all Work/Codex sessions, automatic session launch, or automatic cross-session updates. All environments must read/write the shared records using authorized repository access. The owner should only have to approve decisions and launch a session when the platform requires it, not paste routine completion reports. No recurring job or production workflow is installed by this protocol.

## Launch and resume convention

Publish and verify the full assignment first, then register its ID, ref/path, target branch, dependencies, status and next action. Use the same short prompt to start or resume: "Read the latest SacoCast register on ops/project-coordination in nycguy/saco-coast-watch. Execute [TASK-ID] using [assignment ref/path] on [assigned branch]. Recover current checkpoints, complete independently executable scope, test, publish verified results and update the register. Preserve cost and production restrictions." Include any active execution budget in the prompt. A new session is not a new assignment. Do not infer dispatch or execution state from a GitHub commit. The owner can request a status check without providing a report.

## December 18 coastal intelligence program
Owner-directed [roadmap](COASTAL-INTELLIGENCE-ROADMAP.md) and [Jarvis directive](INTEL-JARVIS-01-ASSIGNMENT.md) establish 32 tracked packages, consolidated into [Work research](INTEL-WORK-01-ASSIGNMENT.md) and [Codex engineering](INTEL-CODEX-01-ASSIGNMENT.md) campaigns. Start with INTEL-001 decision audit and independently reviewed first eligible scopes; preserve existing release order, active writer limits and model/admission gates. This is registered planning, not dispatch evidence.


## Software Development Approach v2.5 and INFRA-006 Symphony roadmap

The governing standard is [Software Development Approach v2.5](SOFTWARE-DEVELOPMENT-APPROACH.md). It separates discretionary model guidance from deterministic enforcement and requires executable acceptance evidence, event-driven successor handling, isolated worktrees, fresh restricted reviewers, functional application validation and external security/cost/production controls.

INFRA-006 is tracked through the [Symphony architecture gap analysis](INFRA-006-SYMPHONY-ARCHITECTURE-GAP-ANALYSIS.md), [v2.5 roadmap](INFRA-006-ROADMAP-V2.5.md) and [prioritized assignments](INFRA-006-PRIORITIZED-ASSIGNMENTS-V2.5.md). These documents are coordination records only. They do not provision infrastructure, start a provider, activate a workflow or authorize production. Existing D1, E1, E2, F1 and H1 assignments retain their original identity and gates.
