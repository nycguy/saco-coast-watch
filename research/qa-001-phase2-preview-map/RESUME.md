# Resume instructions

Resume only after the pinned Playwright Chromium 1234 executable is available
in the managed environment. Do not substitute a system browser.

The browser-independent continuation is complete. Do not rerun the unchanged
browser installation failure as part of this checkpoint. The original blocked
ledger is preserved, and validator v2 already authenticated it as complete but
non-consumable.

From the repository root, using the already recovered scratch artifacts:

```bash
python3 research/qa-001-phase2-preview-map/run_matrix.py \
  --candidate ../phase2-work/candidate \
  --legacy ../phase2-work/legacy-validation \
  --output research/qa-001-phase2-preview-map \
  --fixtures-work ../phase2-work/synthetic-fixtures \
  --build-log-dir ../phase2-work

python3 research/qa-001-phase2-preview-map/test_contract.py --unit

python3 research/qa-001-phase2-preview-map/test_contract.py \
  --matrix research/qa-001-phase2-preview-map/results/matrix.json \
  --source-manifest research/qa-001-phase2-preview-map/results/source-manifest.json \
  --output research/qa-001-phase2-preview-map/results/consumer-contract.json
```

The expected browser run has 19 cases, includes 390 and 1440 CSS pixels, uses
loopback ports 8765 and 8878, denies all non-loopback traffic, and does not
request notification permission or perform delivery. Preserve any measured
failures, especially recovery behavior, rather than changing source code to
make the matrix green.

## Phase 3 P3-B v3 continuation

The browser-independent v3 contract and durable blocked run are complete at
the current assigned baseline. The exact registered v3 lineage is candidate
source `1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a`, candidate
`sacocast-campaign8-1f3e724c6da1`, and baseline
`da1507737261aa5285c3241c6bf4899b4efa15ae`. The v3 run is deliberately
non-consumable until actual browser observations exist.

The deterministic continuation commands were:

```bash
python3 research/qa-001-phase2-preview-map/test_evidence_contract_v3.py \
  --json-report research/qa-001-phase2-preview-map/results/evidence-contract-v3-tests.json

python3 research/qa-001-phase2-preview-map/evidence_contract_v3.py \
  --candidate-root <candidate-v1.3> \
  --legacy-root <legacy-validation> \
  --fixture-root <synthetic-fixtures> \
  --prior-source-manifest research/qa-001-phase2-preview-map/results/source-manifest.json \
  --ledger research/qa-001-phase2-preview-map/results/evidence-v3-blocked-ledger.json \
  --evidence-root research/qa-001-phase2-preview-map \
  --output research/qa-001-phase2-preview-map/results/evidence-contract-v3.json \
  --inventory-output research/qa-001-phase2-preview-map/results/v3-candidate-inventory.json
```

Observed v3 results: 10 tests passed with 0 failures, 0 errors and 0 skips;
inventory validation passed; the durable runner created 19 atomic checkpoints;
the contract classified the ledger as `complete_blocked_non_consumable` with
zero findings and `evidence_consumable:false`. No browser was launched, no
runtime was installed, no network or live service was contacted, and no
notification or production action occurred.

When the separately authorized pinned browser is available, preserve this v3
blocked run and record a new run ID. Do not overwrite receipts or rewrite the
original/v2 ledgers. Any future measured candidate route must prove exact
source/manifest lineage and all required asset status, MIME, final URL, byte
length and SHA-256 values. Any negative PASS must show its registered injected
condition and intended rejection. Map recovery must be measured, and loopback
HTTP must not be reported as hosted HTTPS.

## Phase 3 P3-B-R1 final offline correction

The prior v3 run is historical and must not be overwritten. The R1 producer
requires the separately supplied fixed inventory and authority:

```bash
python3 research/qa-001-phase2-preview-map/durable_runner_r1.py \
  --prepare-blocked \
  --fixed-inventory research/qa-001-phase2-preview-map/results/r1/fixed-inventory.json \
  --authority research/qa-001-phase2-preview-map/results/r1/authority-pins.json \
  --run-root research/qa-001-phase2-preview-map/results/r1/r1-run-p3b-blocked \
  --run-id p3b-r1-blocked-01644c

python3 research/qa-001-phase2-preview-map/evidence_contract_r1.py \
  --authority research/qa-001-phase2-preview-map/results/r1/authority-pins.json \
  --fixed-inventory research/qa-001-phase2-preview-map/results/r1/fixed-inventory.json \
  --candidate-root <candidate-v1.3> \
  --legacy-root <legacy-validation> \
  --fixture-root <synthetic-fixtures> \
  --ledger research/qa-001-phase2-preview-map/results/r1/r1-run-p3b-blocked/p3b-r1-blocked-01644c.ledger.json \
  --evidence-root research/qa-001-phase2-preview-map \
  --output research/qa-001-phase2-preview-map/results/r1/evidence-contract-r1.json

python3 research/qa-001-phase2-preview-map/test_evidence_contract_r1.py \
  --json-report research/qa-001-phase2-preview-map/results/r1/evidence-contract-r1-tests.json
```

R1 result: 19 blocked cases, zero findings, non-consumable. The deterministic
suite passed 8 tests with 0 failures, 0 errors and 0 skips. It did not launch a
browser or install a runtime. No measured result is present, and future
measured input must be independently authority-pinned and byte-backed before
the validator can qualify it.
