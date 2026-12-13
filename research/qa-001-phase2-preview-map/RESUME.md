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
