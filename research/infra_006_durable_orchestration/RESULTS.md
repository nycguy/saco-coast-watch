# INFRA-006-D1 implementation evidence

Task: `INFRA-006-D1`  
Branch: `research/infra-006-durable-orchestration`  
Baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`  
Approved scope checkpoint: `c50a6a971f301aac77c1dc2021e87f10a9fd3132`  
Implementation commit: `9a7f0cb22dfecf967085a529d46e14c2e50b2a17`

Remote publication branch head: `656749421f3e3cc1bc9de76e7540862e4502d145`.
The shell push path was unavailable; GitHub repository API publication produced
equivalent file commits, all of which were read back by the explicit branch ref.
The final bounded-read-retry and duplicate-event test was published at remote
commit `a1dd4f9b07e17e7efdd1600de16dbbc237e36e12` and matches local blob
`a78ceb82bf3a8a1acc1af1d23ca0afbc54d739e1`.

## Result

The isolated deterministic kernel is implemented and locally tested. It does
not make network calls or dispatch providers. A caller must explicitly submit a
committed intent to an external provider and then record the provider receipt;
timeouts become `admission_unknown`, and process restart/lease expiry never
releases permission to retry.

The journal covers:

- SQLite WAL persistence, foreign keys, bounded read retries and an append-only
  idempotent event trail.
- Stable task/scope/attempt identities, dependency DAG checks and successor
  release only after independently accepted dependencies.
- Review/baseline/model/included-budget admission checks, budget reservation and
  actual-use accounting.
- Write-ahead intent, provider receipt uniqueness and digest-only sanitized JSON
  audit export.
- Fenced writer lanes, lease epochs, renewal, persisted expiry holds and
  independent-lane progress.
- Pause/resume/emergency stop and stopped-lane escalation records.
- Unknown admission reconciliation, duplicate receipt prevention and real local
  subprocess crash recovery.

## Reproducible receipts

```text
python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
Ran 10 tests ... OK

python3 -m py_compile research/infra_006_durable_orchestration/*.py
git diff --check
passed
```

The repository-prescribed `bash scripts/validate-local.sh` also passed its
deterministic portions: 194 Python tests, 31 Node tests, artifact assembly and
contract checks. Its final preview/browser stage exited 7 because the managed
preview port `127.0.0.1:8765` refused connections. No preview service was
started or changed for this isolated kernel.

## Gate disposition

This is a tested D1 implementation checkpoint, not live qualification. The
independent result review remains required and must bind to the exact
implementation commit and test evidence. Native provider adapters, hosted
interruption recovery, the 20-transition trial, and production integration are
not claimed and were not changed.
