# INFRA-006-E1 offline process-recovery evidence

Status: **offline process-recovery PASS; native/live E1 remains HOLD**

This checkpoint extends the accepted D1 SQLite kernel without changing
`kernel.py`. It adds a host-independent fixture that starts a real controller
process and a real fake-provider process, communicates through bounded JSONL
stdin/stdout, and persists the provider submission in an atomically replaced
JSON journal.

## Reproduced behavior

1. The controller writes a D1 admission intent.
2. The fake provider durably accepts exactly one idempotency key.
3. The controller writes a handoff marker and is killed with `SIGKILL` before
   the D1 provider receipt is recorded.
4. The provider process is also killed.
5. A fresh provider and controller start from the same journal. The controller
   runs `recover_after_restart`, performs `lookup` only, verifies task,
   attempt, scope digest, intent, fixture identity and receipt, then calls
   `reconcile_unknown`.
6. The provider journal reports `submit_count == 1` and `lookup_count == 1`.
   A second recovery attempt fails closed because the task is already admitted;
   it cannot submit a second request.
7. A delayed provider exceeds the bounded response timeout. The controller
   records `admission_unknown` and does not retry the submission.

## Exact implementation and test evidence

| Check | Command | Result |
| --- | --- | --- |
| Python compilation | `python3 -m py_compile research/infra_006_durable_orchestration/*.py` | PASS |
| D1 + E1 package suite | `python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -q` | PASS, 45 tests |
| Patch whitespace | `git diff --check` | PASS |
| Process fault point | controller killed after `provider-accepted` marker | PASS |
| Provider restart | fresh provider reads prior atomic journal | PASS |
| Controller restart | fresh controller converts durable intent to unknown and reconciles | PASS |
| Duplicate prevention | provider `submit_count == 1` after two recovery attempts | PASS |
| Bounded IPC | delayed provider becomes `admission_unknown` without retry | PASS |

The repository-wide deterministic portion of `bash scripts/validate-local.sh`
also passed: Python 194, Node 248, syntax checks and assembled artifact
verification. Its browser workflow stage remains HOLD because the managed
Chromium executable is absent in this executor; the prescribed local server
could not be bound by the restricted runtime on the first run. No browser was
downloaded and no production or external user workflow was exercised.

The reproducible test is
`research/infra_006_durable_orchestration/test_e1_process_recovery.py`.
The executable fixture is
`research/infra_006_durable_orchestration/e1_process_recovery.py`.
Capability observations are recorded in
`research/infra_006_durable_orchestration/CAPABILITY-OBSERVATIONS.md`.

## Safety and limits

- All provider IDs, model identities and reviewer evidence are synthetic
  offline fixtures. The trusted verifier is exact fixture matching only.
- There is no network client, credential, GitHub mutation, Codex invocation,
  Symphony service, host provisioning, production, Worker/D1, workflow or paid
  service path.
- The fixture proves local process kill/restart and durable lookup semantics;
  it does not qualify native Codex authentication, app-server lifecycle
  receipts, hosted interruption recovery, model/tier provenance, H1 package
  security, a persistent host, E2, F1, or the 20-transition trial.
- The existing D1 kernel remains frozen and independently reviewable. This
  E1 code must receive a separate independent review bound to its exact branch
  HEAD before any adapter or live transition is considered.
- The Claude Code best-practices URL could not be retrieved in this runtime
  (HTTP 403 and browser tunnel failure). No capability claim is based on that
  page; the comparison remains limited to observed Codex behavior and the
  repository's published architecture evidence.

## Next action

Publish this branch and request independent review of the exact E1 diff. Keep
native/live E1, E2, F1, H1 host qualification, production and release gates
closed.
