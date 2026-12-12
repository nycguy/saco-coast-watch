# Large-Artifact Handoff Procedure (Proposed Standard)

- Procedure ID: LARGE-ARTIFACT-HANDOFF-v1
- Scope: private SacoCast research artifacts larger than the supported Codex materialization limit
- Current status: proposed standard pending general Codex qualification
- Artifact-specific evidence: INFRA-002 terrain transfer qualification

## Purpose

Provide a repeatable, zero-recurring-cost handoff for large private research artifacts without reacquiring source data and without exposing restricted research bytes.

## Procedure

1. Ground the existing artifact in the private provider. Record provider, folder, original file name, expected byte count and complete SHA-256. Do not reacquire data when an existing artifact is identified.
2. Preserve the existing artifact and any existing chunks. Never delete or replace them.
3. If the materializer limit is smaller than the artifact or current chunks, create owner-controlled fixed-size chunks no larger than 20 MiB from the verified original byte stream.
4. Upload each new chunk to the existing private research folder with a deterministic sequence in its file name.
5. Create an ordered manifest containing sequence, file name, actual provider identifier, byte count, individual SHA-256, original archive size and original archive SHA-256.
6. Independently retrieve every new provider object through fresh authenticated file references. Stream-hash each retrieval and compare its byte count and SHA-256 to the manifest.
7. Reassemble only in a temporary working directory, in sequence order. Verify the reassembled byte count and complete SHA-256 against the original archive.
8. Run archive integrity testing, then perform safe extraction and any separately authorized scientific-content validation.
9. Publish only permission-cleared metadata and evidence to the assigned research branch. Never publish signed URLs, credentials, restricted source bytes or production data.
10. Record the final checkpoint, unresolved qualification limits and all provider identifiers. Retain both the original provider objects and the new bounded chunks.

## INFRA-002 result

The procedure resolved the documented 32 MiB materialization constraint for the existing 422,154,939-byte terrain archive. The original six private Drive chunks were independently retrieved and matched their recorded hashes. The archive was reconstructed with SHA-256 `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`. Twenty-one new private Drive chunks were uploaded at a maximum of 20,971,520 bytes each and independently retrieved, hashed, reassembled and ZIP-tested successfully.

This establishes the procedure for this artifact. Broad qualification for all future large artifacts remains pending Codex review.
