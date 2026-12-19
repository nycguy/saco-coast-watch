# INFRA-006-D1 independent result review

## Verdict

**REWORK / HOLD — D1 is not independently accepted.**

The published SQLite kernel is a real, provider-neutral, non-production implementation and its reported deterministic tests reproduce. It must not admit successors, qualify a native adapter, start the 20-transition trial, integrate with SacoCast, or change production until the corrective actions below are implemented and independently re-reviewed.

This review is bound to:

- Coordination checkpoint: `9cef6346f9dc405628db970b7d781250d443ac23`
- Candidate branch: `research/infra-006-durable-orchestration`
- Candidate HEAD: `6dee54764edf60da5b851db9cd93cc236de03a8b`
- Baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`
- Assignment: [INFRA-006-DURABLE-AGENT-HARNESS.md](https://github.com/nycguy/saco-coast-watch/blob/9cef6346f9dc405628db970b7d781250d443ac23/docs/coordination/INFRA-006-DURABLE-AGENT-HARNESS.md)
- Reviewed implementation: [research/infra_006_durable_orchestration](https://github.com/nycguy/saco-coast-watch/tree/6dee54764edf60da5b851db9cd93cc236de03a8b/research/infra_006_durable_orchestration)

The review was performed in a separate read-only review session against an exact remote ref. No implementation files, production resources, provider credentials, external dispatch, successor, Oracle, Jarvis, MacBook, paid service, or preview service were used. Backend runtime model telemetry is not independently exposed; under Software Development Approach v2.5 that unknown is recorded, not treated as a blocker. Included-only policy is recorded by the candidate checkpoint and was not expanded.

## Scope and repository compliance

The remote comparison from the registered baseline reports 14 commits ahead and exactly seven added files, all under `research/infra_006_durable_orchestration/**`:

- `CHECKPOINT.json`
- `README.md`
- `RESULTS.md`
- `__init__.py`
- `kernel.py`
- `process.py`
- `test_kernel.py`

The assignment originally names `research/infra-006-durable-orchestration/**`, while the published implementation uses the underscore path. The underscore path is importable and testable, but this is a scope/path discrepancy and is not silently accepted. The coordinator must explicitly amend the registered disposition or move the files under an authorized scope before D1 acceptance.

The candidate correctly remains provider-neutral, local-process-only, and non-production. It does not claim native Codex, Work, regular Chat, hosted interruption recovery, or the 20-transition trial.

## Reproduced evidence

Commands run against an exact scratch copy fetched from candidate HEAD:

```text
python3 -m py_compile research/infra_006_durable_orchestration/*.py
PASS

python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
Ran 10 tests in 0.486s
OK

python3 -m unittest discover -s tests -v
Ran 194 tests
OK

node --test tests/*.mjs alerts/test/*.test.mjs
31 passed, 0 failed

node --check js/*.js js/*.mjs alerts/src/*.mjs
node --check push-sw.js
PASS

git diff --check
PASS
```

The 13-case adversarial suite used local synthetic data and no network/provider path. Results: 3 safety assertions passed and 10 failed because the candidate accepted an unsafe transition or invariant violation.

Passed adversarial controls:

- Concurrent budget reservation had exactly one winner.
- An `admission_unknown` task did not become eligible without authoritative reconciliation.
- Authoritative non-admission stayed quarantined and ineligible.

The browser smoke suite, assembled artifact build, and full `scripts/validate-local.sh` browser stage were not rerun by this review because the assignment prohibits starting a preview/service. The candidate's own report records the managed preview connection refusal and exit code 7; this review does not convert that into a pass.

## Findings

### H1 — Expired writer lane can be stolen; stale owner can renew after fencing is lost

Locations: `kernel.py:397-415`, `kernel.py:524-533`.

When a lane's expiry timestamp is in the past, `prepare_admission` allows a second task to replace `writer_lanes.owner_task` even though the first task still has an intent and no authoritative provider reconciliation. Before the expiry sweep changes the old task to a hold, its old owner can also renew its task lease because `renew_lease` checks only the task's owner/status and does not require the lane to still point to that task and epoch.

Reproduction:

```text
test_expired_lane_is_not_reusable: FAIL expired lane was stolen by a second task
test_stale_owner_cannot_renew_detached_lease: FAIL stale owner renewed a task no longer owning the lane
```

Impact: overlapping work on one writer lane, late provider receipt collision, duplicate/conflicting work, and violation of the stated rule that lease expiry never grants permission to redispatch.

Required repair: treat an occupied lane as fenced regardless of timestamp until authoritative reconciliation/quarantine; require task lease epoch, owner, lane owner, and lane epoch to match for renewal and every receipt/state mutation. Add a process-level race test that runs expiry, admission, renewal and receipt recording concurrently.

### H1 — Completion is not idempotent and permits budget double consumption

Location: `kernel.py:491-508`.

`complete` accepts `terminal_evidence` as an input state. Repeating completion for the same task succeeds and increments `consumed_units` again. The second call has no reservation left to release but still consumes budget.

Reproduction:

```text
test_repeated_completion_is_idempotent_or_rejected:
FAIL repeated completion succeeded; consumed_units=2
```

Impact: a retry or duplicate terminal callback can exhaust the included budget and produce a second terminal event without a new execution.

Required repair: make completion a single-use transition from admitted/running, or make a repeated identical terminal callback a verified no-op keyed by task, attempt, evidence hash and usage receipt. Reject conflicting repeats. Add concurrent duplicate-completion and budget-boundary tests.

### H1 — Direct self-acceptance bypasses independent review

Location: `kernel.py:491-508`.

The public `complete(..., independently_accepted=True)` path moves a task directly to `independently_accepted` without a separate review receipt or artifact-bound reviewer record.

Reproduction:

```text
test_direct_completion_self_acceptance_is_rejected:
FAIL complete(independently_accepted=True) bypassed independent review
```

Impact: an implementer or adapter can release dependencies without independent acceptance, violating D1's explicit independent-review gate.

Required repair: remove the direct self-acceptance transition. Completion must produce only terminal evidence; `independently_accept` must require a non-empty, structured, independently attributable receipt bound to the exact evidence hash, scope revision, baseline, reviewer identity/model/usage provenance as available, and review commit.

### H1 — Terminal tasks can regress to admitted, scoped, or admission_unknown

Locations: `kernel.py:326-345`, `kernel.py:417-460`.

The state-mutating methods do not enforce a transition table. After terminal evidence, the same intent can call `record_provider_admission`, `mark_scoped` can rewrite the task to `scoped`, and `record_admission_unknown` can rewrite it to `admission_unknown`.

Reproduction:

```text
test_terminal_task_cannot_regress_to_admitted:
FAIL terminal task regressed to admitted
test_terminal_task_cannot_regress_via_mark_scoped:
FAIL mark_scoped regressed terminal task to scoped
test_completed_task_cannot_become_unknown:
FAIL completed task regressed to admission_unknown
```

Impact: terminal evidence and dependency decisions are not monotonic; stale callbacks can reopen work or invalidate audit history.

Required repair: define and enforce one explicit transition table for every public mutator. Terminal, independently accepted, successor-eligible, held, quarantined and failed states must reject incompatible callbacks. Make duplicate callbacks idempotent only when their complete content matches the recorded receipt; otherwise reject as conflict.

### H1 — Missing scope/base/model evidence reaches intent-recorded

Locations: `kernel.py:236-282`, `kernel.py:326-338`, `kernel.py:367-415`.

The kernel permits empty `scope_revision`, `baseline_commit`, and `required_model`; accepts an empty scope digest; and has no expected-scope/current-baseline comparison. A task with all three empty values and a non-empty arbitrary review string reached `intent-recorded`.

Reproduction:

```text
test_missing_scope_and_baseline_evidence_is_not_admitted:
FAIL missing scope/base/model evidence reached intent-recorded
```

Impact: stale or forged scope/base/reviewer evidence can pass the claimed admission controls. The v2.5 exception allows unknown backend model telemetry for isolated engineering; it does not permit missing task policy fields or unverifiable review evidence.

Required repair: require non-empty immutable scope, baseline, model and usage fields; validate them against a supplied expected policy/scope record before admission; use structured receipts rather than opaque strings; reject stale scope revision, baseline, artifact hash, reviewer, usage tier, and task identity. Preserve the v2.5 distinction between observed runtime metadata being unknown and required policy evidence being absent.

### M1 — Conflicting duplicate event IDs are silently discarded

Locations: `kernel.py:170-210`.

`INSERT OR IGNORE` makes the same event ID with a changed event type, task, or payload digest look like a harmless duplicate. The API returns `False` instead of rejecting the conflict.

Reproduction:

```text
test_conflicting_duplicate_event_is_rejected:
FAIL duplicate event ID with changed payload was silently ignored
```

Required repair: on duplicate ID, compare all immutable event fields and return an idempotent success only for an exact match; otherwise raise a conflict and record/alert the inconsistency without overwriting the original event.

### M1 — Sanitized audit export leaks free-form control and lane reasons

Locations: `kernel.py:568-585`, `kernel.py:611-625`.

The audit export omits provider IDs, review text, lease owner and hold/failure fields, but exports raw `controls.reason` and `writer_lanes.stop_reason`. These fields accept arbitrary text and can contain task internals or sensitive operational details.

Reproduction:

```text
test_audit_does_not_export_free_form_control_reasons:
FAIL audit exported free-form control/lane reasons
```

Required repair: export only an allowlisted reason code plus a digest, or omit free-form reasons from the sanitized audit. Add redaction tests for every public string field and event metadata.

## Additional positive checks and limitations

- SQLite WAL, foreign keys, bounded read retry, dependency-cycle rollback, same-lane concurrency, independent-lane admission, negative/excess budget checks, unknown reconciliation, authoritative non-admission quarantine, and local subprocess crash-after-intent recovery were reproduced.
- The crash test proves persistence after a local process exits immediately after intent commit. It does not prove hosted interruption recovery or a crash after provider acceptance before receipt persistence; no external adapter exists in D1, so those remain open gates.
- Provider receipt uniqueness across tasks and conflicting receipt IDs were inspected; no additional duplicate-receipt bypass was found in the exercised path.
- No production code, SacoCast application behavior, Worker/D1, schedules, subscribers, GitHub Actions, external provider, or notification path was changed or started.

## Required acceptance sequence

1. Implement the H1/M1 repairs above without widening scope or changing production.
2. Add regression tests for every failed adversarial case, plus real concurrent-process tests for stale epoch/lease and duplicate terminal callbacks.
3. Re-run the ten published D1 tests, the adversarial matrix, deterministic repository tests, and required artifact/browser checks where permitted; report browser/full-suite limitations explicitly.
4. Reconcile the underscore/hyphenated path disposition on `ops/project-coordination`.
5. Obtain a fresh independent D1 result review bound to the repaired exact HEAD. Keep E1/E2/F1, live-host, 20-transition, production and release gates closed.

No successor admission, live adapter qualification, trial credit, production change, Oracle dependency, or Jarvis dependency is authorized by this verdict.
