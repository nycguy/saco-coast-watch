# QA-001 / NOTIFY-004 Phase 2 producer report

## Result

The required non-browser evidence package is published on the assigned branch.
The candidate and legacy artifacts were independently built and verified. The
browser producer matrix did not execute because the required pinned Chromium
runtime could not be installed under the environment's permitted network. This
is a genuine runtime blocker, preserved fail-closed. No browser acceptance is
claimed.

This continuation closes the validator rework scope without altering the
original producer record. Validator v2 independently authenticates the exact
19-case ledger, distinguishes a complete blocked ledger from measured evidence,
and rejects incomplete, fabricated, duplicate, extra, mixed-status,
hash/byte/path-inconsistent, unsafe-flag, and invalid-outcome records.

Continuation authority: assignment commit
`7e5d87cb7cddfc4f92bdd2e4434efa526357409f`, scoped register
`d885e4456a73302f5d73c5834e8003c2f6a154da`, exact baseline
`f1f787c05fa0477a25d2e697399b61c6cc42d8f5`. The continuation is browser
independent and remains confined to this research directory.

## Exact inputs and boundaries

| Item | Value |
|---|---|
| Assigned branch | `research/coastal-platform-release-qualification` |
| Assigned baseline | `55cea319baabef6c8a2200580733fa7185901036` |
| Immutable candidate source | `cf21942f60d77042335eb0349344a00fa69c8bff` |
| Candidate ID | `sacocast-campaign8-cf21942f60d7` |
| Candidate source branch recorded in marker | `implementation/coastal-platform-campaign-8` |
| ENG recovery input | `0ca8f7f2570a46534b0543b78fd526d8b0b04b12`, read-only context |
| Fixture rights | Synthetic only, no geographic meaning |
| Production changes | None |
| External delivery | None |

The assigned coordination branch, ENG-009, SCI-002, production endpoints,
Worker/D1, subscribers, notifications, and schedules were not changed.

## Actual build and validation

The exact candidate was recovered in a clean detached worktree and built with:

```text
python3 scripts/build_campaign8_candidate.py --output <candidate> --offline --commit cf21942f60d77042335eb0349344a00fa69c8bff --branch implementation/coastal-platform-campaign-8
```

Observed result: candidate `sacocast-campaign8-cf21942f60d7`, 99 datasets.

The separate legacy artifact was assembled and checked with:

```text
python3 scripts/build_validation_artifact.py <legacy-validation>
python3 scripts/verify_site_artifact.py <legacy-validation>
python3 scripts/qualify_campaign8_release.py <candidate>
```

Observed results:

- Legacy artifact verification passed.
- Campaign VIII candidate qualification passed with zero failures.
- Candidate publication manifest SHA-256:
  `e0616720b7f495e8f9c33c772e72a62bfa20f17f37cfe12dd4938a2b89414fa3`.
- Synthetic fixture manifest SHA-256:
  `dc967e2f66de20b701a2733a7fa1a99c67de363ce98d141a6460f57911764d3d`.
- Legacy tree manifest SHA-256 and file count are recorded in
  `results/source-manifest.json`.

## Browser execution

The pinned Python dependencies were present, including Playwright 1.60.0 and
Pillow 11.3.0. The managed Chromium 1234 executable was missing. The required
recovery command was attempted:

```text
python3 -m playwright install chromium
```

It failed with HTTP 403 from the pinned Playwright CDN. The harness then
generated a fail-closed matrix with 19 individual `BLOCKED` cases:

- Seven route-identity cases: one positive candidate route and six negative
  route cases covering wrong legacy root, stale marker, mismatched manifest,
  missing asset, wrong-origin redirect, and error/non-HTML response.
- Twelve mixed map cases covering all-success, partial mixed success/404,
  corrupt PNG, bounded delay, all-fail, and recovery/retry at 390 and 1440 CSS
  pixels.

The executable code for those cases remains in `run_matrix.py`; it has not been
represented as measured browser evidence. No screenshots were created because
the browser could not launch.

The verifier unit suite did execute:

```text
python3 research/qa-001-phase2-preview-map/test_contract.py --unit
```

Observed result: passed positive and negative contract assertions. The
blocked matrix contract also validated successfully and is marked
`blocked_by_required_browser_runtime`.

The continuation validator suite also executed:

```text
python3 research/qa-001-phase2-preview-map/test_evidence_validator_v2.py --json-report research/qa-001-phase2-preview-map/results/evidence-validator-v2-tests.json
python3 research/qa-001-phase2-preview-map/evidence_validator_v2.py --matrix research/qa-001-phase2-preview-map/results/matrix.json --source-manifest research/qa-001-phase2-preview-map/results/source-manifest.json --evidence-root research/qa-001-phase2-preview-map --candidate-root ../phase2-work/candidate --legacy-root ../phase2-work/legacy-validation --fixture-root ../phase2-work/synthetic-fixtures --output research/qa-001-phase2-preview-map/results/evidence-validator-v2.json
```

Observed results: 8 deterministic adversarial tests passed, with browser
invocation, runtime installation, and network contact all false. Validator v2
classified the preserved original ledger as
`all_blocked_ledger_non_consumable`, with zero findings and
`evidence_consumable:false`.

The runner was hardened for a future browser-available run: browser launch
failure is separate from per-case errors, exact loopback origins are allowlisted,
service workers are blocked, permission mocks never call the native permission
API, measured recovery can pass or fail only from concrete observations, and
unmeasured recovery is `UNKNOWN` rather than a hypothetical defect. The runner
was not executed in this continuation.

## Consumer interpretation

The consumer contract requires exact candidate identity, exact manifest and
asset hashes, loopback-only evidence, intercepted or denied non-loopback
requests, and all production, hosted HTTPS, physical-device, and notification
flags set false. It explicitly rejects synthetic pixels as geographic evidence.

The recovery case is specified to remain a defect if tiles recover while the
accessible fallback remains visible. It must not be converted to a pass by a
consumer. Since the browser did not launch, that behavior remains unmeasured in
this checkpoint.

## Phase 3 P3-B v3 checkpoint

The registered Phase 3 contract was implemented without changing the original
or v2 ledgers. The exact lineage is assignment baseline
`da1507737261aa5285c3241c6bf4899b4efa15ae`, immutable candidate source
`1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a`, candidate
`sacocast-campaign8-1f3e724c6da1`, and original fixture manifest hash
`dc967e2f66de20b701a2733a7fa1a99c67de363ce98d141a6460f57911764d3d`.
The v3 inventory records 120 candidate files, seven required candidate assets,
99 publication datasets, the immutable 72-file legacy tree, exact loopback
origins `http://127.0.0.1:8878` and `http://127.0.0.1:8765`, and portable
runtime-root placeholders. Its provenance explicitly says self-consistency
only and does not infer external authentication from hashes.

The v3 contract covers seven candidate transport cases and twelve legacy-map
cases: all-success, partial mixed 404, corrupt response, bounded delay,
all-fail, and retry-then-recover at 390 and 1440 CSS pixels. It requires the
injected fault to match the registered case, records nonnegative internally
consistent metrics, and requires recovery to be measured before a verdict can
be assigned. Loopback HTTP with an observed secure context is accepted as a
runtime observation, but it is not treated as hosted HTTPS.

The durable runner created run `p3b-blocked-da150773` using atomic, create-only,
fsync-backed receipts. Resume and finalize were exercised by the deterministic
tests, including interruption/resume, duplicate and tampered checkpoint
rejection, wrong-run and wrong-lineage rejection. The published blocked run
contains 19 receipts. The v3 validator returned:

```text
classification: complete_blocked_non_consumable
case_count: 19 / 19
outcome_counts: BLOCKED=19, PASS=0, FAIL=0, UNKNOWN=0
findings: 0
evidence_consumable: false
```

The v3 test command ran 10 deterministic synthetic/mocked tests with 0
failures, 0 errors and 0 skips. Browser invocation, runtime installation,
network contact, live delivery, production changes and external outreach were
all false. Therefore this checkpoint closes the contract/runner hardening
scope, but it does not close browser qualification and makes no downstream or
NOTIFY-004 acceptance claim.

## Phase 3 P3-B-R1 final offline correction

R1 was executed against exact baseline
`01644c62620a08564f1d5ef0bc8b4cea98ce6d25`. The prior original, v2 and v3
ledgers, fixture hashes and published receipts were preserved. The old v3
runner/output is retained as a historical pointer. R1 uses a separate root and
does not overwrite it.

The independently supplied authority is `results/r1/authority-pins.json`,
hash-pinned to `a0ccbc7666eb28f4bec5a09176e3cb1ca7142fb17b83b90d985bd0e213a6250a`.
It binds the fixed inventory SHA-256
`50616b3fc2180e7b4df9e372ae22b5f0e1664e12369a83b6e2ebfd7f8dd7c673`, the
prior published inventory blob, candidate source and ID, publication manifest,
legacy tree and immutable fixture. The validator refuses a rederived or
tampered inventory as authority.

R1 corrects the persistence boundary with a create-only hard-link publication
after fsync. The run manifest, run directory name, run ID, inventory digest,
authority digest, case IDs, checkpoint filename, checkpoint outer envelope,
inner receipt and final ledger filename/path must agree. Resume refuses malformed
or conflicting receipts; finalize refuses incomplete runs and old or mismatched
ledger paths. A cooperative two-writer regression confirmed exactly one winner
and verified that the loser could not overwrite it.

R1 also refuses measured status without actual durable evidence bytes under the
confined evidence root. Each artifact requires a safe relative path, positive
verified byte count and SHA-256; response records must link to those bytes.
Boolean, empty or unaccounted counters, fixed-inventory tampering, missing or
digest-mismatched evidence, generic negative rejection and unlabeled simulated
evidence all fail closed. Exact candidate/legacy route scope, injected fault,
fallback, liveness and measured recovery remain distinct checks.

Actual R1 result:

```text
classification: complete_blocked_non_consumable
case_count: 19 / 19
outcome_counts: BLOCKED=19, PASS=0, FAIL=0, UNKNOWN=0
findings: 0
evidence_consumable: false
```

The R1 deterministic suite ran 8 tests with 0 failures, 0 errors and 0
skips. It used only temporary local fixtures and mocked/synthetic records;
simulated measured cases were test-only and not published. No browser,
installation, live access, hosting, permission change, notification,
expenditure, external message, register write, production change or downstream
acceptance occurred. P3-D measured qualification and native Work runtime
validation remain separate.

## Open blocker and next action

Install or otherwise make available the repository-pinned Playwright Chromium
1234 executable in the authorized environment. Then run the exact command in
`RESUME.md`. Review actual positive and negative browser results independently
before any downstream use. Do not infer hosted HTTPS, physical-device,
notification, or production acceptance from this package.
