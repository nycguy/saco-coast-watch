# INFRA-006-D1 durable orchestration kernel

This is an isolated, provider-neutral SQLite kernel for the registered D1
assignment. It is not wired to SacoCast application code, GitHub Actions,
Worker/D1, a hosted runtime, or any model provider.

## Guarantees in this checkpoint

- SQLite WAL mode, foreign keys, busy timeout, and append-only idempotent event
  journal.
- Stable `project/task/scope-revision/attempt` identities and a dependency DAG
  with atomic cycle rejection.
- Review, baseline, model, included Standard budget, and dependency checks before
  a write-ahead admission intent is committed.
- Fenced writer lanes with epochs, leases, renewal, persisted expiry holds, and
  independent-lane progress.
- Provider receipt uniqueness and digest-only audit export. Provider IDs, raw
  review text, and event payloads are not included in the exported audit.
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
expiry, redacted JSON audit, and crash/restart recovery in a real subprocess.

This checkpoint is D1 kernel evidence only. It does not qualify native Codex,
Work, regular Chat, an external adapter, hosted interruption recovery, the
20-transition trial, or production use.
