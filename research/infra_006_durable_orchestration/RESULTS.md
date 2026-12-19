# INFRA-006-D1 corrective implementation evidence

Task: `INFRA-006-D1`
Branch: `research/infra-006-durable-orchestration`
Baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`
Reviewed candidate repaired in this continuation: `6dee54764edf60da5b851db9cd93cc236de03a8b`

## Scope

The isolated, importable package under `research/infra_006_durable_orchestration/**`
is the explicitly permitted scope disposition for this corrective continuation.
It remains provider-neutral and local-process-only. No SacoCast application,
Worker/D1, GitHub Actions, schedule, subscriber, production, provider, preview,
Oracle, MacBook, Jarvis, or paid-service change was made.

## Repairs

- Fenced occupied writer lanes remain occupied across expiry and restart until
  authoritative reconciliation; callbacks require task, owner, intent, epoch and
  lane identity to match.
- Completion is atomic and single-use. Identical terminal callbacks are durable
  no-ops; conflicting repeats fail; reservations and actual usage are accounted
  exactly once against the complete budget.
- Direct self-acceptance is removed. Independent acceptance requires a structured
  receipt bound to task, attempt, scope digest, baseline, artifact, reviewer,
  review commit, model and included usage tier.
- A single monotonic task transition table rejects terminal regressions and
  stale callbacks.
- Required policy/scope/baseline/model/usage evidence is non-empty and immutable.
  Only observed backend model telemetry may be recorded as unknown under the
  v2.5 isolated-engineering exception.
- Duplicate event IDs compare task, event type and payload digest; conflicts fail.
- Sanitized audit output is allowlisted and excludes raw reviews, owners, provider
  IDs and free-form control/lane reasons.

## Tests

```text
python3 -m py_compile research/infra_006_durable_orchestration/*.py
PASS

python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
Ran 21 tests ... OK
```

The package tests include the ten previously failed adversarial assertions, three
positive safety controls, real subprocess crash/restart after intent and after
receipt, forked process expiry/admission/renewal fencing, and forked duplicate
completion with one budget effect.

Repository deterministic qualification was also run:

\`\`\`text
python3 -m unittest discover -s tests -v
Ran 194 tests ... OK

node --test tests/*.mjs alerts/test/*.test.mjs
31 passed, 0 failed

node --check js/*.js js/*.mjs alerts/src/*.mjs
node --check push-sw.js
PASS

python3 scripts/build_validation_artifact.py dist
python3 scripts/verify_site_artifact.py dist
PASS
\`\`\`

The prescribed \`bash scripts/validate-local.sh\` was not run because its final
stage starts a local preview service and browser smoke suite, which this
assignment explicitly forbids. No preview or browser service was started for
this isolated non-production correction.

## Gate disposition

This is a tested corrective implementation checkpoint, not independent
acceptance. A fresh independent D1 result review must bind to the repaired exact
HEAD. E1, E2, F1, hosted interruption recovery, the 20-transition trial and all
production/release gates remain held.

