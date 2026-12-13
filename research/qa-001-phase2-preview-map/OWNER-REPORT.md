# QA-001 / NOTIFY-004 Phase 2 producer report

## Result

The required non-browser evidence package is published on the assigned branch.
The candidate and legacy artifacts were independently built and verified. The
browser producer matrix did not execute because the required pinned Chromium
runtime could not be installed under the environment's permitted network. This
is a genuine runtime blocker, preserved fail-closed. No browser acceptance is
claimed.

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

## Consumer interpretation

The consumer contract requires exact candidate identity, exact manifest and
asset hashes, loopback-only evidence, intercepted or denied non-loopback
requests, and all production, hosted HTTPS, physical-device, and notification
flags set false. It explicitly rejects synthetic pixels as geographic evidence.

The recovery case is specified to remain a defect if tiles recover while the
accessible fallback remains visible. It must not be converted to a pass by a
consumer. Since the browser did not launch, that behavior remains unmeasured in
this checkpoint.

## Open blocker and next action

Install or otherwise make available the repository-pinned Playwright Chromium
1234 executable in the authorized environment. Then run the exact command in
`RESUME.md`. Review actual positive and negative browser results independently
before any downstream use. Do not infer hosted HTTPS, physical-device,
notification, or production acceptance from this package.
