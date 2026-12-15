# ENG-009-A11Y-01 checkpoint

Code checkpoint: `afdeacf36501458a68b5c8ad1f61d5bb20989325`  
Branch: `implementation/coastal-platform-campaign-8`  
Assignment: `ops/project-coordination:docs/coordination/ENG-009-A11Y-01-ASSIGNMENT.md`  
Assignment commit: `697bb44e709856afe56a7b93d0a93e2e85a460dd`

## Implemented scope

- Existing native tables, captions, headers, cells and displayed research/scientific content remain unchanged.
- Overflowing `.data-table` containers are detected after render and on resize, named as regions from their captions, given one keyboard tab stop, a visible focus ring, a visible horizontal-scroll cue, and Left/Right/Home/End keyboard scrolling.
- Tables that fit remove the region role, name, focusability and cue, so they add no tab stop.
- A single delegated key handler and one resize handler avoid duplicate listeners across rerenders.

## Verification

Browser: Playwright-managed headless Chromium 151.0.7922.34, Playwright 1.62.0, executable `/home/agent/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome`.

Focused user-facing test:

```bash
python3 scripts/build_platform_artifact.py --offline --output /tmp/sacocast-a11y-artifact
python3 tests/campaign8_a11y_tables.py --base-url http://127.0.0.1:8766/
```

Result: PASS. The test exercised the assembled artifact through `?view=atlas` and `?view=ledger` at 320, 390, 768 and 1440 CSS px; real Tab, ArrowLeft, ArrowRight, Home and End keys; fit-table tab exclusion; rerender; resize; and a fresh-context HTTP 503 catalog control that rendered the explicit missing-catalog state without a table.

Artifact: 98 datasets, publication id `d1c82d03d4868672`. SHA-256: `app.mjs` `2cefa42b289b02a3cb672969350dc93695c20796d1b08d7a4efa268680dc2988`; `styles.css` `ebffb0d20f92c0d10597984db2975c1f3baafc87bdf63ff2c3ebda638a10ca98`; publication manifest `2399d158632363763a304d79c340978f38942526eee25495adfe0fafa1d79c1f`.

Repository checks:

- `git diff --check`, `node --check platform/app.mjs`, and `python3 -m py_compile tests/campaign8_a11y_tables.py`: passed.
- `bash scripts/validate-local.sh` from the clean checkpoint: 405 Python tests passed; 283 Node/Worker tests passed; artifact assembly/verification and map-fallback Chromium smoke passed. The legacy validator then stopped at `tests/tide_outlook_smoke.py` because its expected server at `127.0.0.1:8765` was not running (`ERR_CONNECTION_REFUSED`).

## Open review and limitations

The separately required GPT-6.2 High regular-Chat review remains open for the exact diff and checkpoint. Local Chromium evidence does not establish Safari, physical iPhone, touch, VoiceOver or hosted-preview acceptance. No production, preview hosting, paid usage, private Actions, Worker/D1, notification, schedule, subscriber or scientific-data change was made.

