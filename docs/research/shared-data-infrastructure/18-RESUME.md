# Resume Instructions

1. Read `01-OWNER-REPORT.md`, `02-ROOT-CAUSE-ANALYSIS.md`,
   `05-ACCESS-QUALIFICATION.md`, `17-REMAINING-BLOCKERS.md`,
   `22-TERRAIN-20MIB-CHUNK-MANIFEST.json` and
   `23-INFRA-002-FINAL-COMPLETION-REPORT.md`.
2. Verify the current `research/shared-data-infrastructure` head before editing.
3. Do not touch `main`, Campaign IV, the terrain branch, production, Workers,
   D1, schedules, notifications, or subscriber records.
4. Treat the INFRA-002 terrain transfer and ordered reassembly as qualified for
   this artifact. The original six source objects and the new 21 bounded chunks
   are private and must be retained.
5. For future large packages, use the proposed procedure in
   `24-LARGE-ARTIFACT-HANDOFF-PROCEDURE.md`: ground the existing artifact,
   preserve existing objects, create chunks no larger than 20 MiB when needed,
   publish an ordered manifest, independently retrieve and hash every chunk,
   reassemble in a temporary directory, and verify the complete archive hash.
   Broad Codex qualification of the procedure remains pending.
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

Current architecture status: the compact Phase III package remains Codex-qualified.
The existing large terrain artifact is now transfer- and reassembly-qualified
through the bounded 20 MiB Drive handoff. Scientific-content validation,
redistribution authorization and broad qualification of the general procedure
remain outside that qualification.
