# Codex Cross-Environment Qualification Prompt

Perform this exact qualification in the Codex environment for `nycguy/saco-coast-watch`. Do not modify `main`, Campaign IV, the terrain branch, production, Workers, D1, schedules, notifications, or subscriber records.

## Artifact

- Provider: private Google Drive
- Drive file ID: `16kBUp0u7AgyLo9CyptLqqVLy3MHO6rrO`
- File name: `research-handoff-saco-pilot-01-phase-iii-portable.zip`
- Expected size: 652,548 bytes
- Expected SHA-256: `bd362bc94a23ea54f0ec58c54197f049021d10c4c8bcf07ff3c1c1a86ec12c36`
- Classification: CLASS C, private-only

## Required procedure

1. Retrieve the file through the authorized authenticated Google Drive connector. Do not make it public and do not ask the owner to download and re-upload it.
2. Record the provider file ID, returned size, and retrieval timestamp.
3. Calculate SHA-256 independently. Fail if the size or hash differs.
4. Extract into a temporary directory using a safe extractor. Reject path traversal and absolute paths.
5. Confirm `RESEARCH-CHECKPOINT.json`, `processed/scenarios/scenario-summary.json`, and the shared-data package documentation exist.
6. Run `python3 scripts/shared_data/qualify_artifact.py <extracted package root>` from this branch or an equivalent copied script.
7. Compare the deterministic output to:

```json
{"regular_file_count":108,"extracted_bytes":7450400,"scenario_schema_version":1,"scenario_count":5}
```

## Success

Success requires the exact file ID, 652,548 bytes, expected SHA-256, successful extraction, all required files present, and exact deterministic output. Record the Codex environment, retrieval method, and timestamp in `05-ACCESS-QUALIFICATION.md` and update the registry status to `codex_verified` only after all checks pass.

## Failure

Any unavailable file, permission error, network restriction, checksum mismatch, incomplete download, corrupt ZIP, missing required file, or output mismatch is a qualification failure. Do not weaken TLS, publish the file, embed credentials, or substitute a Work-local copy.

