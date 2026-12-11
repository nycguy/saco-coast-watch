# Reproduce Research

From repository root, using Python standard library unless browser checks are needed:

```sh
python3 docs/next-generation/experiments/acquire.py
python3 docs/next-generation/experiments/acquire_followup.py
python3 docs/next-generation/experiments/acquire_targeted.py
python3 docs/next-generation/experiments/science.py
python3 docs/next-generation/experiments/spectrum_validation.py
python3 -m unittest discover -s docs/next-generation/experiments -p 'test_*.py' -v
```

Acquisition overwrites timestamped samples in this branch. Preserve an evidence revision before re-running. Date-bound historical/research queries are intentionally fixed; edit bounds explicitly for a new research cohort, never silently relabel old data current. Requests are public and read-only, capped and run with four concurrent workers. Failed endpoints remain evidence. No script contacts notification send APIs.

For the approved browser suite, install tests/requirements-browser.txt in an isolated virtual environment and install that Playwright's bundled Chromium. Run:

```sh
python3 docs/next-generation/experiments/audit_browser.py
python3 docs/next-generation/experiments/prototype_smoke.py
bash scripts/validate-local.sh
```

The production audit performs read-only page navigation and disclosures; it never presses enrollment or send controls. Prototype tests use a local ephemeral server and demo-only preferences. Baseline suite uses existing mocked delivery tests and does not deploy or send real notifications. Research prototype camera panel intentionally has no copied frames because extended retention rights were not established.

Serve docs/next-generation/ locally to navigate the prototype. No production workflow or artifact allowlist includes it. Do not manually dispatch inherited workflows from the research branch.
