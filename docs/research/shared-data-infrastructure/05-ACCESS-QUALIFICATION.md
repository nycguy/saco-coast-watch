# Access Qualification

## Codex direct-transfer result

Status: **qualified** for the specified compact private artifact.

Qualification was performed against the latest branch checkpoint
`eff1964a49b6eff4f19f1bcaaf8534d3c828c53b` on 2026-12-12 UTC.

### Artifact and provider evidence

- Provider: private Google Drive
- File ID: `16kBUp0u7AgyLo9CyptLqqVLy3MHO6rrO`
- File name: `research-handoff-saco-pilot-01-phase-iii-portable.zip`
- MIME type: `application/zip`
- Parent folder ID observed from Drive metadata: `146q85X4Aw0g_ycsRn8lPEE3Kv9ox7xGa`
- Retrieval method: authenticated Google Drive connector
  - `google_drive_get_file_metadata` for metadata and visibility
  - `google_drive_fetch(download_raw_file=true, include_base64=false)` for raw bytes
  - `download_file` for the connector-returned private Sediment file reference
- Authentication: existing connected Google Drive account, profile `mikewiley.nyc@gmail.com`
- Local verification observation: `2026-12-12T03:59:01Z`
- Connector-reported size: 652548 bytes
- Independently measured size: 652548 bytes
- Independently calculated SHA-256:
  `bd362bc94a23ea54f0ec58c54197f049021d10c4c8bcf07ff3c1c1a86ec12c36`

The metadata response reported `shared=false`, a single owner permission for
`mikewiley.nyc@gmail.com`, and `source_visibility_status=permission_metadata_available`.
No Drive permission or sharing state was changed.

### Independent repeatability

The raw connector fetch and materialization were performed twice, producing
two separate local file references:

1. `/workspace/attachments/07ddbf6d-9d89-4ed9-b740-b6aa3163b132/...`
2. `/workspace/attachments/9bc7e533-7a8d-43ef-ba19-1a10e0ecc789/...`

Both copies were 652548 bytes and produced the exact expected SHA-256. The second
retrieval did not use the first local copy.

### Archive and deterministic processing

For each retrieved copy:

- ZIP integrity test: passed (`unzip -t`; no compressed-data errors)
- Safe extraction: passed
  - 128 ZIP entries
  - absolute paths rejected
  - traversal components rejected
  - symlink entries rejected
  - resolved extraction targets constrained beneath the temporary package root
- Required files: present
  - `RESEARCH-CHECKPOINT.json`
  - `processed/scenarios/scenario-summary.json`
  - shared-data package documentation, including `README.md` and Codex handoff documents
- `scripts/shared_data/qualify_artifact.py` from the qualified branch script blob
  `6a64c174822d825888c96732e3fc7664bc6218f2`:
  - `regular_file_count: 108`
  - `extracted_bytes: 7450400`
  - `scenario_schema_version: 1`
  - `scenario_count: 5`

The portable package intentionally omits representative-data files referenced by
the complete research manifests. This qualification covers the portable ZIP,
not the complete terrain archive.

### Security and cost findings

- Private Drive access worked through the existing authenticated connector.
- No public link was created.
- No sharing permissions were changed.
- No credentials, OAuth tokens, or signed transfer URLs were committed.
- TLS verification was not disabled.
- No paid service or billing was activated.
- Only the compact qualification artifact was transferred.
- The temporary connector download reference was used inside the execution
  environment and is not part of the durable record.

### Reusable transfer workflow

For a future private artifact:

1. Read Drive metadata by exact file ID and confirm MIME type, size, parent, and
   visibility metadata.
2. Fetch raw bytes with the authenticated Drive connector using a non-inline file
   reference.
3. Materialize the returned private file reference in the execution environment.
4. Record the provider file ID, observed UTC time, connector-reported size, local
   size, and SHA-256.
5. Test archive integrity, safely extract with traversal/absolute-path/symlink
   rejection, and run the package-specific deterministic validator.
6. Repeat the fetch independently when the transfer is being qualified.

This workflow is suitable for NOAA, USGS, UNE, LiDAR, bathymetric, connectivity,
and hydrodynamic research packages subject to their access and redistribution
terms.

### Large and chunked package limitation

This qualification used a 652548-byte single-file package. The materialization
tool used here documents a 32 MiB maximum per downloaded Sediment file. Large
archives therefore require either a supported larger-file materializer or
owner-created Drive chunks, each independently fetched and hash-verified, then
reassembled and verified against a manifest. The existing six terrain chunks
remain unqualified for independent Codex reassembly. No large archive was
transferred during this qualification.

## Previous Work qualification

Work previously demonstrated upload, independent Drive retrieval, checksum
verification, extraction, and deterministic processing of the same artifact.
This Codex run independently reproduced those results from the private Drive
file.

