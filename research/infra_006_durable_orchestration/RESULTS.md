# INFRA-006-D1 third corrective implementation evidence

Task: `INFRA-006-D1`  
Branch: `research/infra-006-durable-orchestration`  
Baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`  
Prior corrective checkpoint: `eac1436107509308191b9a090694da9539238b8f`  
Current implementation commit: `d9e65241df231f528cc4020f1ab13cd32aaa7380`

## Scope and repairs

This continuation is limited to the explicitly permitted package
`research/infra_006_durable_orchestration/**`. It remains provider-neutral,
local-process-only and non-production. No application, Worker/D1, workflow,
schedule, provider, preview, Oracle, MacBook, Jarvis or paid-service change
was made.

The legacy migration repair now:

- quarantines every schema-v1 task, regardless of whether its legacy review
  field is populated, structured-looking or accompanied by a valid scope
  digest;
- preserves task state, fences, intents, receipts, event history and budgets;
- blocks new attempts while any prior task remains unresolved in migration
  quarantine;
- keeps active, unknown and terminal legacy rows from being re-reviewed or
  admitted through ordinary callbacks until their required reconciliation
  state is safe; and
- rejects malformed or opaque persisted v2 review evidence at eligibility and
  admission. Such state can be replaced only by a fresh trusted re-review.

The previous ten correction groups remain in place: lane fencing, atomic
single-use completion, independent artifact-bound acceptance, monotonic state
transitions, immutable policy evidence, event conflict detection, audit
redaction, explicit boolean independence, trusted authorization boundaries and
the original adversarial controls.

## Reproducible validation

```text
python3 -m py_compile research/infra_006_durable_orchestration/*.py
PASS

python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -q
Ran 43 tests ... OK
```

The 43-test package suite passed five consecutive runs. It includes the
original 27 kernel tests, the original 13-case adversarial matrix, and new
cross-product migration tests for opaque/populated/structured-looking legacy
receipts, valid and missing scope digests, active/unknown/terminal rows,
blocked new attempts, malformed v2 review state, trusted revalidation,
interrupted migration rollback and second initialization.

Independent scratch validation also passed:

```text
independent adversarial reconstruction: 13/13
migration quarantine/fence preservation/restart idempotence: PASS
synthetic interrupted migration rollback and retry: PASS
ambiguous complete legacy row quarantined: PASS
strict stale/wrong/replayed trusted evidence checks: PASS
unconfigured verifier provider/result denial: PASS
audit event/payload redaction and event digest: PASS
causal crash/recovery and multiprocess checks: 4/4 PASS
```

Repository qualification passed:

```text
python3 -m unittest discover -s tests -q
Ran 194 tests ... OK

node --test tests/*.mjs alerts/test/*.test.mjs
31 passed, 0 failed

node --check js/*.js js/*.mjs alerts/src/*.mjs
node --check push-sw.js
PASS

python3 scripts/build_validation_artifact.py <scratch-artifact-dir>
python3 scripts/verify_site_artifact.py <scratch-artifact-dir>
PASS
```

The earlier `RESULTS.md` base64 publication defect is corrected here: this
file is published as actual UTF-8 Markdown and was verified by human-readable
remote retrieval. The prescribed `bash scripts/validate-local.sh` was not run
because its final stage starts a preview/browser service prohibited by this
assignment. No preview or production service was started.

## Gate disposition

This is a tested implementation checkpoint, not self-acceptance. A fresh
independent D1 review must bind to implementation commit
`d9e65241df231f528cc4020f1ab13cd32aaa7380` and the subsequent checkpoint.
External verifier/provider credential qualification, H1, E1, E2, F1, hosted
interruption recovery, the 20-transition trial and all production/release
gates remain held. No live dispatch, additional spending or production change
occurred.
