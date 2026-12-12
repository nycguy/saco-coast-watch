# Root Cause Analysis

## Failure

Campaign IV could not retrieve the nine UNE Phase II packages even though Phase II reports stated that they had been saved.

## Evidence-based cause

The Phase II research branch preserved package names and expected hashes, but the package bytes and stable retrievable storage identifiers were not present in GitHub. The owner report referred to saved storage but did not expose durable Library file IDs in the repository handoff. Campaign IV searched accessible repository and Drive locations and found no package files. Exact-title and exact-name searches in the current ChatGPT Library also returned no package matches.

The practical failure was an unqualified handoff contract. A report saying that a package was saved is not a transfer mechanism. The handoff lacked all of the following as machine-usable evidence:

- a stable provider and file identifier;
- access classification and reader permissions;
- an independently tested retrieval procedure;
- a recorded retrieved size and hash;
- an expiration or retention statement;
- an explicit Codex qualification result.

## Contributing factors

- Scratch workspace files were available to the Work session but are not durable or automatically visible to Codex.
- GitHub repository manifests recorded hashes but intentionally excluded raw archives.
- ChatGPT Library search access does not prove that a package was saved in the current accessible Library surface.
- A public repository cannot safely be used for private UNE data or unresolved redistribution rights.
- The previous handoff conflated Work-local persistence with cross-environment availability.

## Corrective control

Every handoff now requires a stable storage identifier, provider, access method, checksum, size, classification, retention policy, and a qualification state of `work_verified`, `codex_verified`, or `pending`.

