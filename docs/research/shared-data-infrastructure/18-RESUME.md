# Resume Instructions

1. Read `01-OWNER-REPORT.md`, `02-ROOT-CAUSE-ANALYSIS.md`, `05-ACCESS-QUALIFICATION.md`, and `17-REMAINING-BLOCKERS.md`.
2. Verify the current `research/shared-data-infrastructure` head before editing.
3. Do not touch `main`, Campaign IV, or the terrain branch.
4. Retry UNE recovery only through newly identified authorized storage or a bounded source-specific reacquisition.
5. Run `python3 scripts/shared_data/validate_registry.py docs/research/shared-data-infrastructure/06-ARTIFACT-REGISTRY.json docs/research/shared-data-infrastructure/07-ARTIFACT-REGISTRY-SCHEMA.json`.
6. Run the tests and the qualification script against a retrieved artifact.
7. Update the registry and access report only with observed bytes, identifiers, hashes, and test results.
8. Leave the architecture status `pending` until Codex independently passes the qualification prompt.

