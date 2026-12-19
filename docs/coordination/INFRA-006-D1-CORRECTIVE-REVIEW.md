# INFRA-006-D1 corrective independent review

## Verdict

**REWORK / HOLD — D1 is not accepted.**

All seven original corrective defect groups pass the reproduced 21-test kernel suite and the independent 13-assertion adversarial matrix at the exact corrected implementation. Four additional material safety defects remain, including a legacy-migration admission bypass. D1 must not release successors, qualify an adapter, start the 20-transition trial, integrate with SacoCast, or change production until the residual defects below are repaired and independently re-reviewed.

## Binding and independence

- Coordination branch/checkpoint: `ops/project-coordination` at `ad819967eccc1e726d5f2a35671d26378527d4f6`.
- Assignment: `docs/coordination/INFRA-006-DURABLE-AGENT-HARNESS.md`, current assignment blob `4cd1045fe0a0c3cfb186e0176c739f314477c2a6`.
- Candidate branch: `research/infra-006-durable-orchestration`.
- Corrected checkpoint: `25fde6887a7276904cbd78018e1cf03538af8f92`.
- Corrected code commit: `f83b0b35dd13008ddd35a4a3a7088cd031d50c57`.
- Corrected evidence commit: `21d9a97a68e4b0e9afc99476dd096ef71d6d3e47`.
- Prior reviewed candidate: `6dee54764edf60da5b851db9cd93cc236de03a8b`.
- Original baseline: `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a`.
- The authorized underscore-package disposition is accepted as recorded in the corrected checkpoint; no path relocation was inferred.

This review used a separate read-only scratch copy fetched from the exact corrected remote blobs. The six reviewed blobs hash to the remote code commit: `README.md` `7c0b9725e77732a8779340f6c31b65c6cb01b9cf`, `RESULTS.md` `2fa9a1a2849feae3f180783fc8baccbaca3df722`, `__init__.py` `9faf933e757930cb5ae8ca2b27bc91bc6f1db473`, `kernel.py` `72b0cceea191aff2be89676ac271ed6f66a06d4c`, `process.py` `451ff607b993e890d370065eee53b4bacbdc2910`, and `test_kernel.py` `5909439cf9ea97bbdd77576893daf68394e70148`. No implementation, production, provider, preview, workflow, dispatch, spending, or successor action was performed.

Model/backend runtime attestation is not exposed programmatically in this review. Under Software Development Approach v2.5 this is recorded as unknown, not used as a blocker. The review used the registered included-only/Standard policy evidence; no paid fallback, network call, provider credential, or real dispatch was used.

## Reproduced evidence

Commands against the exact corrected package:

```text
python3 -m py_compile research/infra_006_durable_orchestration/*.py
PASS

python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
Ran 21 tests in 0.526s
OK
```

The 21-test command was repeated five times, including the real subprocess crash tests and forked process race tests; all five runs passed 21/21 (0 failures). The crash tests are causal: the subprocess exits with code 17 after durable intent or provider-receipt persistence, and the parent observes `admission_unknown` or `admitted` respectively. The forked expiry/admission/renewal and duplicate-completion tests exercise separate processes and verify final durable state and one budget effect.

The independent original adversarial matrix reproduced 13/13:

- Expired occupied lane remains fenced.
- Stale detached owner cannot renew.
- Completion is single-use; identical duplicate is a no-op and conflicting repeat fails.
- Direct self-acceptance is rejected.
- Terminal state cannot regress to admitted, scoped, or `admission_unknown`.
- Empty scope, baseline, or required-model policy evidence is rejected; opaque review is rejected.
- Conflicting duplicate event identity/content is rejected.
- Free-form control and lane reasons are absent from audit.
- Concurrent same-budget reservation has one winner.
- Unknown admission remains ineligible without authority.
- Authoritative non-admission remains held and ineligible.

For comparison, the prior independent review at `ff74f92b6f235cdccc9b5cdb420db7204c251c77` recorded the original candidate at 3/13 controls and 10 failed assertions. The corrected code passes the same matrix independently, rather than relying only on the implementer-added regressions.

## Seven corrective groups

1. Lane fencing across expiry, restart, owner, task, epoch, intent and lane identity: PASS.
2. Atomic single-use completion, exact duplicate idempotence and one budget effect: PASS.
3. Structured artifact-bound independent acceptance and direct self-acceptance rejection: PASS for the exercised D1 API.
4. Monotonic task transition table and stale callback rejection: PASS.
5. Non-empty immutable policy/scope/baseline/model/usage evidence, including the v2.5 isolated-engineering observed-model exception: PASS for newly created tasks.
6. Exact duplicate event identity/content checking: PASS.
7. Allowlisted audit redaction of provider IDs, owners and free-form control/lane reasons: PASS for the tested internal event IDs and reasons.

## Remaining defects requiring rework

### R1 — Legacy migration can admit an empty-scope task (HIGH)

`kernel.py:229-241` adds `scope_digest TEXT NOT NULL DEFAULT ''` to legacy tasks, but `prepare_admission` at `kernel.py:550-572` does not reject an empty migrated scope digest or require a structured migrated review receipt. Reproduction:

```text
Create a schema-v1 database with a review-cleared task.
Initialize it with corrected f83b0b35.
Observed scope_digest: ''
prepare_admission(...): ACCEPTED; status=intent-recorded
```

This defeats the new evidence gate on an existing durable database. Repair by failing closed on legacy tasks, requiring explicit re-review/reconstruction of complete scope evidence before admission, and adding a migration regression that proves no legacy task can reach intent-recorded with missing evidence.

### R2 — Missing `independent:true` is accepted for scope review (MEDIUM/HIGH)

`_validate_scope_receipt` at `kernel.py:450-463` rejects only when `independent is False`; omission or another non-true value is accepted. A structured receipt with all other fields valid and no `independent` field reached `review-cleared`. Repair by requiring `receipt.get("independent") is True`, and add omission, false, and non-boolean regressions.

### R3 — Caller-supplied authority is not authenticated (HIGH boundary defect)

`reconcile_unknown` at `kernel.py:651-687` treats any non-empty caller-supplied `provider_receipt_id` as authoritative and treats `authoritative_non_admission=True` as proof. Likewise, reviewer identity/model/review commit fields are structured strings, not authenticated attestations. Reproduction with `provider_receipt_id="forged-id"` changed an unknown task to `admitted`.

The package is correctly described as provider-neutral and non-production, so this is an external-verification boundary rather than a claim of live capability. It nevertheless prevents acceptance for any adapter or live gate and is not safe if these public methods are exposed to an untrusted caller. Repair by requiring a separately verified/signed receipt or trusted internal verification boundary, and make forged/caller-supplied authority fail closed. Do not count v2.5's unknown backend-model exception as authorization.

### R4 — Public arbitrary event IDs leak through audit (MEDIUM)

`append_event` accepts arbitrary non-empty event IDs at `kernel.py:256-290`, while `audit` exports `event_id` at `kernel.py:930`. Reproduction: appending `SECRET-EVENT-ID` caused that value to appear in the sanitized audit JSON. This contradicts the allowlisted-audit guarantee if the public event API is used with sensitive IDs. Repair by hashing/allowlisting exported event identifiers or restricting the API to internal event constructors, with a regression for arbitrary IDs.

## Gate disposition

D1 remains **REWORK/HOLD**. The seven requested corrections are technically effective, but R1 alone is an acceptance-blocking safety defect. R2 and R4 require direct code/test repair; R3 remains an explicit hard boundary that blocks any external adapter or live use until independently verified authority exists.

E1, E2, F1, hosted interruption recovery, the 20-transition trial, native/provider adapter qualification, production integration and all release gates remain closed. No live dispatch, successor launch, production change, additional spending or preview was authorized or performed.
