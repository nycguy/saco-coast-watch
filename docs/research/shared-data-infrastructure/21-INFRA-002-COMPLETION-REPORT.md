# INFRA-002 Completion Report — Large Private Research Artifact Transfer Qualification

- Assignment ID: INFRA-002
- Assignment: Large private research artifact transfer qualification
- Assigned branch: `research/shared-data-infrastructure`
- Execution environment: `ccarenv_b64_Y2NhcmVudl8zNmMzYjcwMWZlZDA4MTkxYjFkODBhZGExZTM4YmJkNw`
- Observed: 2026-12-12 UTC
- Final checkpoint: **checkpoint_completed_partial_scope**
- Qualification outcome: **not fully qualified**
- Production impact: none

This report recovers and publishes the actual results of the completed assignment attempt. No Drive data was reacquired during this recovery.

## Durable artifact evidence

The existing manifest identifies the private CLASS_C archive:

- Archive: `research-handoff-coastal-terrain-representative-data.zip`
- Provider: private Google Drive
- Folder ID: `1KC3Xiq8cN5TXjJVkEAonoLHTUsmqVHqj`
- Expected archive size: `422154939` bytes
- Expected archive SHA-256: `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`

All six manifest objects were independently read through the authorized Google Drive metadata connector. Each reported the expected title, size, parent folder, `shared=false`, owner-only permission metadata, and manifest SHA-256.

| sequence | Drive file ID | file name | size bytes | SHA-256 |
|---:|---|---|---:|---|
| 0 | `13xTMob0BCSauzfvrBMEbDa1xFVJqHbl4` | `terrain-representative.part.00` | 83886080 | `ede495409bdcac67b1c71d1a97ae5001a745fd2772b1248459a1f311fe4817d3` |
| 1 | `1eK4sHom_bol11rxQ1mcgJh_6mstO724F` | `terrain-representative.part.01` | 83886080 | `ca8ef336978abfa495388df07ced2aa2367c2bc1e2f12c0f02190d2004e857bb` |
| 2 | `1qxyjZ-kooacB2Tbe0BA-K7bxn0VfgNMu` | `terrain-representative.part.02` | 83886080 | `552faaa89baf921142fe0f8e4f75e7ba85f463cc25286bf74b6bad3af5998fbf` |
| 3 | `1MX_iUzM5E5UEvv6TfPrx5GOfe64Nmt9Y` | `terrain-representative.part.03` | 83886080 | `cee091c58309282e613e6d1db8a312365f98a5ea27aaf389b8c9be9122ea5b75` |
| 4 | `1tWkiUBbEw-rGeaGkdj0-VtxpCRiyisvd` | `terrain-representative.part.04` | 83886080 | `10a7b0ed83a99a34c2334d7641900902dbea090ec6c83b7e721dddc853da57b0` |
| 5 | `1-lGwuOIc_L40y83sXUK2_6W1wnfG-91f` | `terrain-representative.part.05` | 2724539 | `66a2659cfb686dcb5556f28c20d6d268aa398a2bbd5a0aa74c4cedf8eaee5948` |

These are durable provider identifiers and expected checksums from the existing branch manifest and metadata observations. They are not a claim that the chunk bytes were independently hashed in this run.

## Tests and actual observations

Passed:

1. Coordination protocol and current register read from `ops/project-coordination`.
2. Assigned branch, AGENTS guidance, artifact registry, classification, security, budget, handoff, manifest, and transfer scripts inspected.
3. Six exact Drive metadata reads completed.
4. Six raw connector fetches returned private file references with the expected reported sizes.
5. Production restrictions were preserved: no main/terrain/production/Worker/D1/schedule/notification/subscriber changes; no sharing changes; no credentials or signed URLs committed.
6. Existing reassembly and safety scripts were confirmed:
   - `scripts/shared_data/assemble_chunks.py`
   - `scripts/shared_data/verify_artifact.py`
   - `scripts/shared_data/safe_extract.py`

Not passed because the transfer path was unavailable:

- The supported `download_file` materializer rejected the 83,886,080-byte chunks because its executor limit is 32 MiB.
- Direct shell materialization of the connector-signed raw URL failed through the managed proxy; an escalated attempt returned HTTP 403 / CONNECT tunnel failure.
- An inline raw fetch for an 80 MiB chunk closed the connector transport before returning bytes.
- A narrow restricted-egress environment-change request retaining the existing allowlist and adding only Drive/storage hosts was not applied because confirmation did not complete.

Therefore, no byte-level independent chunk checksums, concatenation, archive checksum, ZIP integrity result, safe extraction result, or scientific-content result is claimed.

## Reusable workflow

For the next execution, in a temporary directory:

1. Read exact Drive metadata for each manifest ID.
2. Materialize each chunk through a supported path that handles at least 83,886,080 bytes, or use owner-created chunks below the executor limit.
3. Stream-hash each local chunk and compare size/hash to `20-TERRAIN-CHUNK-MANIFEST.json`.
4. Run:
   `python3 scripts/shared_data/assemble_chunks.py 20-TERRAIN-CHUNK-MANIFEST.json <parts-dir> <archive>`
5. Run ZIP integrity testing.
6. Run:
   `python3 scripts/shared_data/safe_extract.py <archive> <fresh-output-dir>`
7. Validate terrain contents, provenance, source metadata, CRS/datum declarations, checksums, and deterministic scientific outputs.
8. Keep raw archive and extracted research contents private; publish only permission-cleared evidence.

## Remaining blockers

- Large private chunks remain unqualified at the byte level.
- The complete archive has not been reassembled or integrity-checked.
- Scientific contents, CRS/datum metadata, and representative terrain products have not been validated.
- The 32 MiB materializer limit remains unresolved.
- Drive quota headroom and long-term provider limits remain unmeasured.
- No public publication or sharing authorization for the research archive itself exists.

## Next executable task

Provide a supported >32 MiB private-file materializer or approve the narrow restricted-egress path for Drive and the connector storage host. Then execute only the missing gates: independent chunk downloads and hashes, `assemble_chunks.py`, archive integrity, `safe_extract.py`, and scientific validation. Do not reacquire data or repeat the metadata work already recorded here.

