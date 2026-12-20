# INFRA-006 | v2.5 implementation roadmap

Version 2.5 | 2026-12-20 ET | No live or production authorization

This roadmap supersedes the phase-summary portion of `INFRA-006-DURABLE-AGENT-HARNESS.md` for new work while retaining all original assignment IDs, evidence and gates. It does not duplicate or reopen accepted D1 work.

## Target architecture

GitHub assignment -> deterministic controller journal -> readiness verifier -> isolated worktree/executor -> immutable evidence -> fresh restricted reviewer -> acceptance verifier -> successor event.

Symphony, native Codex, Claude Code or another executor is selected behind the executor adapter. No executor may directly mutate the register, bypass the journal, mint a successor or release production.

## Current baseline

| Lane | Current evidence | Status |
|---|---|---|
| C1 | Actual read-only capability probes | Recorded |
| D1 | Accepted isolated SQLite kernel with process/concurrency evidence | Accepted, frozen unless a material defect appears |
| D1-RQ1 | Narrow D1-only technical review capability under v2.5 | Accepted prospectively; historical runtime HOLD retained |
| E1 | Offline fake-provider and subprocess/JSONL preparation | Offline PASS; live/native HOLD |
| E2 | Role/dependency qualification | Held |
| F1 | 20-transition owner-offline trial | Not started; zero credit |
| H1 | Symphony source/security/package work | Corrective HOLD; no host qualified |
| Claude comparison | Documentation benchmark only | Not a provider decision |

## Priority queue

### G0. Control contract and acceptance schema

Owner lane: coordination documentation plus independent technical assessment. Dependencies: none.

Define machine-readable assignment, event, receipt, evidence and verdict schemas while preserving current Markdown assignments. Include scope digest, baseline, writer lane, provider idempotency key, budget receipt, reviewer identity, artifact hash, functional-test receipt and successor decision.

Exit: schemas are published, examples validate, stale scope and missing evidence return HOLD, and the parallel Codex assessment has a pinned comparison result.

### G1. Deterministic enforcement wrapper

Owner lane: Codex engineering. Depends on G0 and accepted D1.

Implement or adapt the D1 kernel behind a narrow controller interface. Enforce dependency readiness, writer fencing, pause/stop, budget admission, path ownership, worktree identity, append-only events and safe unknown handling outside model instructions.

Exit: deterministic tests prove no admission on stale scope, missing review, competing writer, paused/stop state, nonincluded budget, unsafe path or missing acceptance; crash/restart preserves state and duplicate events are no-ops.

### G2. Executor adapter qualification

Owner lane: Codex engineering with separate reviewer. Depends on G1 and H1 package/security disposition.

Qualify native Codex first using the least-custom supported route. Qualify Symphony's adapter only if the pinned package, host, credentials, model/tier and restart behavior are independently verified. Claude Code remains a comparison adapter and must not be introduced by assumption.

Exit: one bounded nonproduction task has a real provider receipt, exact scope correlation, durable result readback and a deliberate lost-callback reconciliation. Any ambiguity is held without resubmission.

### G3. Worktree and permission broker

Owner lane: Codex engineering. Depends on G1.

Create one clean Git worktree per writer, record branch/path ownership, deny overlapping mutable paths, remove only clean abandoned worktrees, and enforce tool/network/secret allowlists at the wrapper or host boundary.

Exit: concurrent disjoint tasks pass; overlapping tasks are rejected; a stopped task cannot write after lease fencing; no fixture exposes credentials; cleanup is reproducible.

### G4. Reviewer and acceptance verifier

Owner lane: separate read-only reviewer. Depends on G0 and G1.

Create fresh-context reviewer admission with exact assignment/artifact refs, read-only permissions, no implementation tools and independent identity. Add machine-verifiable acceptance packets, including application build, browser/rendered behavior, asset reachability and stale/malformed/boundary cases where relevant.

Exit: reviewer accepts a clean fixture, rejects each stale/missing/forged/incorrect packet, and cannot modify the candidate. A functional app failure blocks successor eligibility even when unit tests pass.

### G5. Event-driven successor and recovery loop

Owner lane: Codex engineering. Depends on G2, G3 and G4.

Process durable events for completion, acceptance, dependency changes, pause, stop, timeout, provider reconciliation and recovery. Dispatch successors only after all deterministic gates pass. Emit a blocker/stopped-work event when the queue cannot advance.

Exit: at least two independent lanes demonstrate automatic continuation, one lane remains held without blocking the other, controller restart resumes from journal, and the same event cannot produce two successors.

### G6. Bounded E1/F1 qualification and cutover decision

Owner lane: existing INFRA-006 owner and independent reviewers. Depends on G2-G5 plus every original E1/E2 gate.

Run the original E1 native holdout, then the original F1 20-transition trial. No owner prompts, launches, result transfers or routine repairs count as acceptable transition behavior. Keep Project Watch and Liveness Watchdog until parity is independently accepted.

Exit: all 20 transitions have receipts, accepted artifacts, independent verdicts, zero duplicate/conflicting assignments, zero manual relay, restart and pause/stop evidence, cost evidence and full UTC audit. Otherwise remain HOLD and publish the exact failing gate.

## Stop conditions

Stop and record HOLD on unknown provider admission, stale baseline, missing reviewer identity, unverified model or usage, any secret exposure, budget uncertainty, competing writer, failed required test, unavailable host, dependency audit failure, production-path access or an attempted retry without authoritative non-admission evidence.

## Non-goals

This roadmap does not provision a host, create an account, use Oracle, use a MacBook, add a paid API, activate GitHub Actions, change production, modify Worker/D1, replace the current reviewer rules, or authorize a provider migration.