# Resume Instructions

1. Read `01-OWNER-REPORT.md`, `02-ROOT-CAUSE-ANALYSIS.md`,
   `05-ACCESS-QUALIFICATION.md`, and `17-REMAINING-BLOCKERS.md`.
2. Verify the current `research/shared-data-infrastructure` head before editing.
3. Do not touch `main`, Campaign IV, the terrain branch, production, Workers,
   D1, schedules, notifications, or subscriber records.
4. Treat the compact Phase III private Drive transfer as Codex-qualified. For a
   new artifact, repeat the exact metadata -> raw connector fetch -> private
   file-reference materialization -> size/SHA-256 -> safe extraction ->
   deterministic validation workflow documented in `05-ACCESS-QUALIFICATION.md`.
5. For future large packages, first establish a supported materializer for the
   package size. If chunking is required, fetch each private Drive chunk
   independently, verify its manifest hash and order, reassemble in a temporary
   directory, and verify the complete archive hash before extraction.
6. Retry UNE recovery only through newly identified authorized storage or a
   bounded source-specific reacquisition.
7. Run `python3 scripts/shared_data/validate_registry.py
   docs/research/shared-data-infrastructure/06-ARTIFACT-REGISTRY.json
   docs/research/shared-data-infrastructure/07-ARTIFACT-REGISTRY-SCHEMA.json`.
8. Run the tests and the qualification script against every newly retrieved
   artifact.
9. Update the registry and access report only with observed bytes, identifiers,
   hashes, and test results.
10. Keep private research archives in the owner's private provider. Publish only
    permission-cleared compact derived products when redistribution terms allow
    it.

Current architecture status: direct Codex retrieval of the specified private
Google Drive artifact is qualified. The complete terrain archive and the
restricted UNE packages remain outside that qualification.
