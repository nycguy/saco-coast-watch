# SacoCast cross-environment coordination protocol

Canonical coordination branch: `ops/project-coordination`.
Canonical register: `docs/coordination/PROJECT-REGISTER.json`.

This is a documentation-only coordination branch. Do not merge it to main or deploy it. Existing task branches retain their own engineering records and evidence. This register indexes them; it does not replace them.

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

Private scientific archives belong in the owner's private Drive. Use the qualified connector materialization procedure in the shared-data-infrastructure branch. For larger files, use a verified supported larger-file mechanism or bounded chunks below the reported 32 MiB materialization limit, with ordered chunk hashes and full archive hash. Large transfers remain unqualified until independently demonstrated. Do not publish private provider credentials, temporary signed URLs, or restricted data. Keep private identifiers in access-controlled records. Public GitHub may contain only permission-cleared code, manifests without sensitive details, and eligible compact derived products.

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

## Launch convention

Use a short assignment: "Read the current SacoCast project register on ops/project-coordination and execute task [ID] on its assigned branch. Inspect current evidence and dependencies, preserve production restrictions, publish a tested checkpoint and final report tagged with the task ID." Detailed task-specific scope and acceptance criteria remain in the referenced branch documents. The owner can request a status check in Chat without supplying a report.
