# INFRA-006 | Symphony architecture gap analysis

Version 1.0 | 2026-12-20 ET | Nonproduction assessment

## Purpose

This report evaluates the current SacoCast Symphony direction against Software Development Approach v2.5 and the official Claude Code best-practices benchmark. It is an evidence review of the repository's current records, not a claim that a live Symphony deployment exists.

## Evidence reviewed

- `docs/coordination/PROJECT-REGISTER.json` on `ops/project-coordination`
- `docs/coordination/SOFTWARE-DEVELOPMENT-APPROACH.md`
- `docs/coordination/INFRA-006-DURABLE-AGENT-HARNESS.md`
- `docs/coordination/INFRA-006-H1-ASSIGNMENT.md`
- `docs/coordination/SYMPHONY-ORCHESTRATION-MIGRATION-PROPOSAL.md`
- `docs/coordination/INFRA-006-E1-OFFLINE-INTEGRATION-PREP.md`
- accepted D1 and H1 checkpoints recorded by the register
- official Claude Code best practices: https://code.claude.com/docs/en/best-practices
- official Codex documentation and interfaces:
  - https://learn.chatgpt.com/docs/codex/cli
  - https://learn.chatgpt.com/docs/non-interactive-mode
  - https://developers.openai.com/blog/codex-as-a-platform
  - https://learn.chatgpt.com/docs/github-action

## Capability matrix

| Control or capability | Demonstrated in current records | Gap / risk | Required disposition |
|---|---|---|---|
| Durable task state | D1 SQLite journal and explicit states accepted in isolated scope | Not connected to real Symphony/provider events | Preserve D1; integrate through a versioned adapter contract |
| Intent before submission | D1 intent and receipt correlation tested offline | No live submission or timeout-after-submit proof | Test external admission unknown once on a qualified route |
| Dependency resolution | DAG and blocked states in D1 | Successor creation is not event-driven in production | Add deterministic ready-queue and successor event processor |
| Retry and recovery | Offline unknown/restart fixtures reported; bounded reads proposed | No real provider recovery, no proof that retries cannot duplicate | Require provider identity lookup or quarantine, never blind resend |
| Parallel isolation | Assignment-level writer lanes and detached scratch worktrees appear in evidence | Worktree creation and cleanup are not controller-enforced | Add worktree broker, ownership record and cleanup checks |
| Reviewer independence | D1 RQ1 provides a narrow read-only qualification route | No general fresh-context restricted reviewer service | Add reviewer admission with immutable artifact binding and read-only permissions |
| Acceptance evidence | Strong repository checkpoint discipline and exact hashes in many reports | Evidence is not consistently machine-validated at transition time | Define a schema and verifier that can return PASS/HOLD |
| Functional validation | Repository approach requires assembled artifact and browser checks for app work | Orchestration records do not yet require functional application behavior | Add product smoke contract and artifact reachability gate |
| Secret and credential protection | H1 has tested deny-by-default GitHub adapter work and redaction requirements | Mostly preparation; no accepted host-level enforcement | Put secrets outside model context and enforce at process/tool boundary |
| Spending and quota limits | Standard included-only and no-paid-fallback rules are documented | No external meter or admission proof in Symphony | Require budget receipt before admission and hard stop on exhaustion |
| Production restrictions | Coordination records repeatedly prohibit production changes | Restrictions are largely policy text until host/repository controls exist | Add branch, environment, token and release-policy enforcement |
| Event-driven dispatch | One bounded historical automatic successor is recorded | No accepted durable event loop or successor dispatcher | Implement event journal, wake/reconcile loop and handoff processor |
| Host durability | Virtual-host screening and runbooks exist | No authenticated restartable host is qualified | Keep H1 host qualification HOLD |
| Native Codex integration | Codex exec/app-server interfaces were inspected; one cloud isolation route was qualified in a separate lane | No accepted subscription-native automatic adapter for INFRA-006 | Qualify the least-custom supported route first |
| Claude Code alternative | Official features map to hooks, worktrees, restricted reviewers and event starts | No SacoCast account, cost or provider qualification | Keep as a bounded comparison track only |

## Architectural conclusion

The current Symphony implementation should be treated as a promising executor substrate around an accepted local control kernel, not as a production-capable orchestrator. The most important missing property is not another conversational prompt. It is deterministic ownership of the transition from accepted evidence to a single successor admission, including ambiguity handling after an external send.

The required architecture is:

1. GitHub assignment and register records define immutable intent.
2. A persistent controller journal evaluates readiness and owns event transitions.
3. A provider adapter performs exactly one externally identifiable admission.
4. A reconciler resolves callbacks, polling and ambiguous submissions.
5. A reviewer adapter returns a restricted, fresh-context verdict bound to the artifact.
6. A verifier checks executable acceptance and application behavior.
7. Only then does the successor event enter the ready queue.

No provider, Symphony host or Claude session may bypass this sequence.

## Native Codex findings

Native Codex can potentially remove custom code at the execution edge:

- `codex exec` provides bounded non-interactive execution, structured output and resume.
- `codex app-server` provides a lifecycle/event surface for a host application.
- the official SDK provides a programmatic start/resume/streaming interface.
- the official GitHub Action provides a bounded CI integration, but it is not a zero-cost subscription-native replacement and must not receive unnecessary secrets.

The current SacoCast evidence does not prove that any of these routes can autonomously admit the required Codex, Work or regular Chat lanes under the current account and cost policy. Therefore the controller must use capability probes and immutable receipts, not documentation assumptions. The first implementation should make the adapter swappable, then qualify native Codex before building more Symphony-specific behavior.

## Claude Code findings

Claude Code offers a strong harness benchmark: short project instructions, reusable skills, deterministic hooks and deny rules, pass/fail checks, evidence output, fresh restricted subagents, worktree isolation, event/schedule starts and autonomous effort control. Those features address several current SacoCast deficiencies.

It does not remove the need for a SacoCast control plane. GitHub authority, provider admission ambiguity, cross-provider dependency state, private receipt storage, zero-spend enforcement, project-specific science gates and production release controls remain external responsibilities. Claude Code should be evaluated as an execution engine behind the same contract, not adopted as the contract itself.

## Severity and exit conditions

- Critical: no deterministic external enforcement of admission, cost, credentials and production restrictions.
- High: no live provider receipt/reconciliation proof; no restartable Symphony host; no event-driven successor processor.
- High: no general restricted reviewer and no machine-verifiable acceptance packet.
- Medium: worktree provisioning, cleanup and functional app verification are requirements but not yet an accepted controller capability.
- Informational: reasoning effort can remain agent-selected; it must be recorded where visible and never substitute for model, cost or review verification.

INFRA-006 should not advance to F1 or any cutover until the critical and high gaps have objective evidence.