# Access Qualification

## Successful Work qualification

1. Work accessed the local Phase III portable terrain artifact.
2. Work calculated its SHA-256: `bd362bc94a23ea54f0ec58c54197f049021d10c4c8bcf07ff3c1c1a86ec12c36`.
3. Work uploaded it to private Drive file `16kBUp0u7AgyLo9CyptLqqVLy3MHO6rrO`.
4. Work fetched the file independently using the Drive connector and received a 652,548-byte file reference.
5. The retrieved file was downloaded into the execution environment.
6. The retrieved SHA-256 matched the source hash.
7. ZIP extraction and archive integrity testing passed.
8. Extracted contents were inspected.
9. Deterministic processing produced five scenario records and 7,450,400 extracted bytes.

The package's own checksum manifests were also inspected. They intentionally reference files that belong to the separate representative-data package, including large rasters, charts, source metadata, and original vector acquisitions. Those files are absent from this portable package. The ZIP container passed `unzip -t`, and all portable files needed by the qualification script were present, but the embedded manifests cannot be reported as fully passing for this portable variant. This is a package-scope limitation, not a checksum mismatch of the retrieved ZIP itself.

## Codex qualification

Status: pending.

The connected Work session did not initiate an independent Codex execution against the private Drive file. The exact executable prompt is in `14-CODEX-QUALIFICATION-PROMPT.md`. Until that prompt succeeds in Codex, criterion J is intentionally open.

## Security observations

- Drive access used the authenticated connector.
- No public link permission was created or changed.
- No TLS verification was disabled.
- No credentials or signed transfer URLs were committed.
- The temporary retrieval URL was used only inside the execution environment and is not part of the durable handoff.

