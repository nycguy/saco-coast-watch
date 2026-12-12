# Incremental Update Design

1. Resolve the source and current registry record.
2. Compare the expected artifact identifier, size, and SHA-256 with the private repository.
3. Reuse a verified existing object when the hash matches.
4. Acquire only missing or changed source files into a temporary staging area.
5. Verify each file before adding it to a new immutable package version.
6. Detect duplicate timestamps and revised source records.
7. Preserve provisional, approved, superseded, and unavailable states.
8. Run deterministic processing and tests against the staged package.
9. Publish a new registry record only after all checks pass.
10. Keep the prior last-known-good package unchanged.

Research archive maintenance, operational current observations, and public application publication remain separate workflows. A partial download is never promoted to the qualified or publication folder.

The reusable scripts in `scripts/shared_data/` implement manifest validation, SHA-256 verification, safe extraction, and deterministic artifact qualification. Provider-specific acquisition remains bounded and source-specific rather than embedded in the application runtime.

