# INFRA-006-D1 durable orchestration kernel

This is an isolated, provider-neutral SQLite kernel for the registered D1
assignment. It is not wired to SacoCast application code, GitHub Actions,
Worker/D1, a hosted runtime, or any model provider.

## Guarantees in this corrective checkpoint

- SQLite WAL mode, foreign keys, busy timeout, and append-only event journal
  with exact duplicate identity/content checking.
- Stable `project/task/scope-revision/attempt` identities and a dependency DAG
  with atomic cycle rejection.
- Structured, immutable scope/review/baseline/model/usage evidence before a
  write-ahead admission intent is committed.
- Fenced writer lanes with epochs, leases, renewal, persisted expiry holds, and
  independent-lane progress. Expiry never steals a lane; every callback checks
  owner, task, attempt, epoch, intent and lane identity.
- A monotonic task transition table. Terminal evidence cannot be reopened, and
  completion is a single-use atomic budget operation. Exact duplicate terminal
  callbacks are no-ops; conflicting repeats fail.
- Independent acceptance is a distinct structured receipt bound to the task,
  attempt, scope digest, baseline and exact artifact. Direct self-acceptance is
  rejected; observed backend model "unknown" remains the v2.5 isolated-
  engineering exception, not a substitute for policy evidence.
- Existing schema-v1 databases migrate transactionally to schema v2. Every
  legacy row is quarantined without deleting task history, fences, intents,
  receipts or budgets; even a populated or structured-looking legacy review
  value is not trusted. Quarantined tasks cannot create new attempts until an
  explicit trusted revalidation or authoritative reconciliation completes.
- Persisted v2 review evidence must have the kernel's exact digest form before
  eligibility or admission; malformed or opaque state fails closed and can be
  replaced only by a fresh trusted re-review.
- Review, provider-receipt, non-admission and result-review claims cross an
  injected trusted-verifier boundary. The default is deny, exact task/attempt/
  scope/baseline/intent/epoch/artifact/reviewer bindings are checked, and tests
  use only an offline synthetic verifier fixture.
- Provider receipt uniqueness and allowlisted audit export. Provider IDs, raw
  review text, owner fields, and free-form control/lane reasons are not
  included in the exported audit; arbitrary internal event identifiers are
  replaced by deterministic public digests.
- `admission_unknown` recovery that accepts only an authoritative receipt or an
  authoritative non-admission; it never blindly re-dispatches after a timeout,
  lease expiry, or process restart.
- Pause, resume, emergency-stop, stopped-lane escalation, budget reservation and
  actual-use accounting.
- A local process driver used only to prove SQLite state survives a hard process
  exit. It contains no network or provider-dispatch path.

## Test command

```sh
python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
```

The test suite covers DAG release, duplicate identity and receipts, concurrent
same-lane writers, independent-lane progress, budget limits, controls, lease
expiry, redacted JSON audit, crash/restart after intent and after receipt in a
real subprocess, forked concurrent-process fencing/completion races, actual
schema-v1 migration for active/unknown/terminal rows, strict boolean
independence, trusted-verifier forgery rejection, audit identifier hashing and
the original 13-case adversarial matrix.

This checkpoint is D1 kernel evidence only. It does not qualify native Codex,
Work, regular Chat, an external adapter, hosted interruption recovery, the
20-transition trial, or production use.

## E1 offline process-recovery extension

`e1_process_recovery.py` and `test_e1_process_recovery.py` are a separate,
non-production E1 fixture. They start a real controller and fake-provider
process, use bounded JSONL IPC, kill the controller after durable provider
acceptance, restart both processes, and reconcile by lookup without resubmitting
the idempotency key. See `E1-RESULTS.md` and `E1-CHECKPOINT.json` for exact
evidence. This does not qualify native Codex, app-server, Symphony, a hosted
runtime, or any live transition.

