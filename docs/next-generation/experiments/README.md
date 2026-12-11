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

## Completion Cohort

Existing first-cohort evidence is retained. The completion scripts write under evidence/completion; most network bounds are deliberately fixed to the recorded research dates. Re-running acquisition changes current evidence hashes/timestamps, so preserve an immutable revision first. Run these in order from the repository root:

```sh
python3 docs/next-generation/experiments/completion_acquire.py
python3 docs/next-generation/experiments/completion_followup.py
python3 docs/next-generation/experiments/completion_third.py
python3 docs/next-generation/experiments/archive_probe.py
python3 docs/next-generation/experiments/completion_analysis.py
python3 docs/next-generation/experiments/location_analysis.py
python3 docs/next-generation/experiments/historical_dossiers.py
python3 docs/next-generation/experiments/build_dossiers.py
python3 docs/next-generation/experiments/schema_validation.py
python3 docs/next-generation/experiments/inventory.py
python3 docs/next-generation/experiments/planning_model.py
python3 docs/next-generation/experiments/catalog_completion.py
node docs/next-generation/experiments/notification_replay.mjs
python3 -m unittest discover -s docs/next-generation/experiments -p 'test_*.py' -v
python3 docs/next-generation/experiments/completion_browser.py
python3 docs/next-generation/experiments/production_interactions.py
python3 docs/next-generation/experiments/package_consistency.py
```

The schema validator uses the existing environment's jsonschema package and records its version; it is not a production dependency and no automatic installation is performed. Browser scripts require the repository-pinned Playwright/Pillow environment. Extra NERACOOS/metadata samples preserve exact request URLs in their .meta.json, and can be repeated with completion_acquire.fetch(id,url). completion_analysis minimizes unnecessary public contact/owner fields before publication and records original/retained hashes. Do not commit unminimized source contacts. Network scripts never call notification send/enrollment endpoints, dispatch workflows or write application state.

Archive point-subset HTTP400, failed endpoint alternatives, capped NCEI first attempts and the original parser failure remain explicitly retained. These are not passed integration tests. Prototype offline worker scope is research-only and must remain excluded from production artifact copy lists.
