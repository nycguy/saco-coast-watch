# INFRA-006 | prioritized v2.5 implementation assignments

Version 2.5 | 2026-12-20 ET

These assignments are the actionable queue for the roadmap. They preserve the original INFRA-006-D1/E1/E2/F1/H1 identities and do not duplicate their active scopes.

## INFRA-006-G0 | Event, evidence and acceptance contract

- Baseline: current `ops/project-coordination` HEAD and accepted D1 checkpoint `73888f15d868539f1250cd857b9c3a44031ef6b6`.
- Dependencies: none.
- Allowed writes: new contract schemas, deterministic fixture validators and coordination report only.
- Forbidden: provider dispatch, credentials, host provisioning, product code, workflow activation and production.
- Acceptance: valid packets pass schema and hash checks; stale scope, missing dependency, missing reviewer, nonincluded usage, ambiguous admission and missing functional evidence return HOLD; malformed JSON and duplicate event IDs are rejected deterministically.
- Evidence: commands, fixture inputs, expected/observed dispositions, hashes and a report linked from the register.
- Reviewer: fresh read-only technical reviewer against the exact commit.

## INFRA-006-G1 | Enforcement wrapper and journal integration

- Baseline: accepted D1 only; do not modify the accepted D1 branch in place.
- Dependencies: G0.
- Allowed writes: isolated engineering branch/worktree and its tests; no coordination register edits by the implementer.
- Acceptance: real process restart, concurrent writer fencing, dependency isolation, pause/stop, budget denial, path ownership, idempotent event replay and admission-unknown quarantine all pass. No network dispatch is permitted.
- Stop: any need for provider credentials, host provisioning or a second controller implementation.
- Handoff: exact code commit, test receipt, audit export and next adapter seam.

## INFRA-006-G2 | Native executor adapter qualification

- Baseline: G1 accepted candidate and current H1 security/package disposition.
- Dependencies: G1, H1 security closure, exact included-only native capability preflight.
- Allowed writes: adapter branch, mock and bounded nonproduction integration tests.
- Acceptance: one real task receipt binds task ID, scope digest, baseline, intent and provider ID; lost callback reconciles the original admission; no duplicate submission; terminal evidence is read back and independently accepted.
- Stop: unknown model/tier/usage, ambiguous admission, missing host restart proof, secret exposure, or any paid route.
- Evidence: private provider receipt plus sanitized GitHub report. No live E1/F1 credit until independently accepted.

## INFRA-006-G3 | Worktree and permission broker

- Baseline: G1 accepted candidate.
- Dependencies: G0 and G1.
- Allowed writes: wrapper and deterministic tests in an isolated branch.
- Acceptance: each writer receives a unique worktree and path lease; overlap is denied; stale lease cannot write; clean abandoned worktrees are reclaimed; denied secrets and unsafe network/path calls are recorded without disclosure.
- Stop: permission enforcement exists only in prompt text or requires broad credentials.

## INFRA-006-G4 | Independent reviewer and functional verifier

- Baseline: G0 contract and the existing reviewer rules.
- Dependencies: G0 and G1.
- Allowed writes: read-only reviewer fixtures and verifier tests only.
- Acceptance: a fresh reviewer with no edit/dispatch tools correctly accepts a clean candidate and rejects every stale, forged, incomplete, same-session or functionally failing packet. Browser/rendered application checks are required for UI changes.
- Stop: reviewer can edit, reviewer context is reused, artifact binding is unverifiable, or application behavior is inferred from build success.

## INFRA-006-G5 | Event-driven successor loop

- Baseline: G1-G4 accepted.
- Dependencies: G2, G3 and G4.
- Allowed writes: controller event loop, reconciliation tests and sanitized operational report.
- Acceptance: completion and independent acceptance events produce exactly one eligible successor; pause/stop blocks new admission; an unrelated ready lane continues; controller restart resumes; stopped or unknown lanes produce an actionable event; duplicate delivery is a no-op.
- Stop: any owner relay, blind retry, unbounded polling, duplicate successor or cross-lane write.

## INFRA-006-G6 | Original E1/F1 qualification

- Baseline: existing INFRA-006 E1/E2/F1 assignments, not this document alone.
- Dependencies: all original live/native/reviewer/cost gates plus G2-G5.
- Allowed writes: only the registered test branch and evidence paths.
- Acceptance: original E1 holdout and original F1 20-transition criteria, including zero owner prompts, zero manual result transfer, independent acceptance for every transition, full audit, restart/recovery, pause/stop and zero duplicate/conflict.
- Stop: any missing receipt, unknown admission, model/tier uncertainty, unverified cost, production access or failed independent review.
- No trial credit: G0-G5, offline fixtures and documentation commits never count as live transitions.

## Parallel Codex coordination contract

A parallel Codex technical assessment should read this file, the current register, the approach and the gap analysis from `ops/project-coordination`. It should publish its assessment against the same G0-G6 IDs, exact baseline and evidence schema. It must not create a second controller, modify the accepted D1 kernel, provision infrastructure or launch a duplicate provider task. The coordinator will reconcile the two assessments in GitHub by exact commit and acceptance packet, not by conversational summary.