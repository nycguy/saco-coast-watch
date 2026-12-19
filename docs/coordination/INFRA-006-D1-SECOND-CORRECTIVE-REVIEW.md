# INFRA-006-D1 second corrective independent result review

Task: `INFRA-006-D1`  
Review mode: independent second corrective result review; no implementation edits  
Policy: Software Development Approach v2.5; Standard included-only; Fast off; no paid fallback  
Coordination branch/head: `ops/project-coordination` at `44ea94523c9d4c2c3f9dacfb605905390fe753d4`  
Implementation branch/head: `research/infra-006-durable-orchestration` at `eac1436107509308191b9a090694da9539238b8f`  
Implementation code commit: `8861af296b57fa369a3cbfef6e0bae66b7099606`  
Implementation evidence commit: `474e6ba384d2f6965150c3292e93033929fb3a24`  
Prior corrected checkpoint: `25fde6887a7276904cbd78018e1cf03538af8f92`  
Baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`

## Definitive isolated-D1 verdict

**REWORK / HOLD.**

The seven previously verified correction groups and three of the four latest correction groups pass independent validation. R1 remains materially unsafe for an ambiguous legacy row: migration can treat an opaque legacy review value as sufficient when the row already has a valid scope digest, leaving the task eligible without quarantine or separately verified re-review. D1 acceptance is not cleared.

The published implementation evidence also has a packaging defect: the remote `RESULTS.md` blob (`3d94bdb70140a11e8ea2c86da7bb2f416304f60e`) is base64 text whose decoded content is the intended Markdown, rather than UTF-8 Markdown as stored. The checkpoint JSON blob (`3e04e2ff6d228e912882c9b07b726e44c7331ab0`) is readable JSON. This report treats the decoded results only as review input and does not silently ratify the malformed publication.

## Remote scope and integrity

The implementation files were fetched from exact checkpoint `eac1436...` and their remote blob IDs matched the reviewed local copies:

- `kernel.py`: `e5f88580d8fbeaf0fbd8171d71d0d488a03ce434`
- `process.py`: `5b0fdc8f31a866f66b90760bfbc8fa485a47b63a`
- `test_kernel.py`: `54ac468e95bc3b38822fdcd58966d3516cd5a52c`
- `test_adversarial.py`: `58457ff0ce3ad4a9660c85964556842ebde505ef`
- `README.md`: `9d11be1e7bab7b7a2dcbbb75909ef41e181245c5`

The permitted underscore package is the exact reviewed scope. No implementation, production, Worker/D1, workflow, provider, preview, Oracle, MacBook, Jarvis or spending change was made.

## Reproducible validation

All commands used local synthetic data only.

```text
python3 -m py_compile research/infra_006_durable_orchestration/*.py
PASS

python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -q
Ran 40 tests ... OK
```

The 40-test controller suite passed five consecutive runs. An independent reconstruction of the original adversarial matrix, using a separate fixture and offline verifier, passed **13/13**:

```text
PASS 01 expired lane remains fenced
PASS 02 detached stale owner cannot renew
PASS 03 completion is single-use
PASS 04 direct self acceptance rejected
PASS 05 terminal provider callback cannot regress state
PASS 06 terminal task cannot regress to scoped
PASS 07 terminal task cannot regress to unknown
PASS 08 malformed policy/review rejected
PASS 09 conflicting event rejected
PASS 10 audit redaction enforced
PASS 11 concurrent budget has one winner
PASS 12 unknown admission is not eligible
PASS 13 authoritative non-admission stays held
SUMMARY 13/13 passed
```

Additional independent checks passed:

```text
schema-v1 migration: quarantine, fence preservation, restart idempotence PASS
synthetic interrupted migration: rollback of data phase and retry PASS
strict verifier: stale evidence rejected PASS
strict verifier: wrong intent binding rejected PASS
strict verifier: exact provider replay idempotent PASS
strict verifier: cross-task replay rejected PASS
unconfigured verifier: provider authority denied PASS
unconfigured verifier: result authority denied PASS
audit: arbitrary event ID and payload redaction/digest PASS

causal crash/recovery and multiprocess checks: 4/4 PASS
python3 -m unittest discover -s tests -q: 194 PASS
node --test tests/*.mjs alerts/test/*.test.mjs: 31 PASS
node --check js/*.js js/*.mjs alerts/src/*.mjs: PASS
node --check push-sw.js: PASS
build_validation_artifact.py + verify_site_artifact.py: PASS in scratch artifact
```

The prescribed `bash scripts/validate-local.sh` was not run because its final stage starts a preview/browser service, prohibited by this assignment. No preview or production service was started.

## Per-finding disposition

### R1 — legacy migration: REWORK / HOLD

The normal schema-v1 fixture passes: all four review-cleared/active/unknown/terminal rows are quarantined, the active lane owner and intent remain intact, schema version advances to 2, second initialization is idempotent, and a synthetic migration interruption rolls back the data phase and retries successfully.

A separate adjacent-state probe exposes a bypass:

1. Create a valid current task so its immutable `scope_digest` is populated.
2. Mutate only persisted state to `status='review-cleared'`, `review_receipt='opaque-legacy-review'`, and `schema_version='1'`.
3. Initialize the corrected kernel.
4. Observed result: `migration_quarantine` count is 0 and `eligible(task)` is `True`.

The migration condition `_policy_evidence_complete(row) and row["review_receipt"]` treats a non-empty opaque legacy review value as sufficient. It does not require the separately verified current-scope re-review mandated for ambiguous legacy rows. This is a material admission-bypass defect. Repair recommendation: every version-1 task with a legacy/opaque review representation must remain quarantined until a structured, trusted current-scope re-review is persisted; do not use truthiness of the old receipt as proof.

### R2 — explicit boolean independence: PASS

Scope and result review paths require `receipt.get("independent") is True`; omission, `False`, strings and integer values were rejected. Structured task, scope, baseline, usage and artifact bindings were independently exercised.

### R3 — trusted authorization boundary: PASS for isolated kernel, live authority still unqualified

The default verifier configuration denied scope review, provider authority and result authority. A strict offline synthetic verifier rejected stale evidence, wrong intent binding and cross-task replay, while allowing an exact duplicate provider callback. The kernel binds purpose and task/attempt/scope/baseline/intent/epoch/artifact/reviewer fields before the verifier call and does not export verifier evidence or secrets.

This is only an offline injectable boundary. It is not provider attestation, credential qualification or live authorization. Those remain separate gates and are not claimed here.

### R4 — audit event identifiers and redaction: PASS

Arbitrary event IDs are absent from public audit and replaced with deterministic digests. Raw event payloads, control/lane reasons, provider IDs and operational owner fields were absent. Private duplicate identity/content conflict behavior remained enforced.

## Previously verified seven corrections

Independent adversarial and targeted validation retained all seven:

1. occupied-lane fencing across expiry, restart, owner and epoch races;
2. atomic single-use completion and one budget effect;
3. direct self-acceptance rejection and structured independent receipts;
4. monotonic state transitions and terminal non-regression;
5. immutable non-empty policy/scope/baseline/model/usage evidence;
6. exact duplicate event identity/content conflict rejection; and
7. sanitized audit redaction.

## Remaining gates

D1 remains isolated and non-production. External verifier/provider identity and credential qualification, H1 security closure, native Codex/Work/Chat qualification, E1, E2, F1, hosted interruption recovery and the 20-transition trial remain held. No live dispatch, successor admission, self-acceptance, additional spending or production change is authorized by this review.
