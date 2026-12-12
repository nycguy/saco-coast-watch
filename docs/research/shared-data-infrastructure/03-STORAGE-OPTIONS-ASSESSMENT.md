# Storage Options Assessment

| Option | Work read/write | Codex read/write | Privacy | Retention and limits | Qualification state | Decision |
|---|---|---|---|---|---|---|
| Private Google Drive | Connector search, upload, fetch, folder operations tested | Not yet tested for private-file retrieval in this assignment | Private permissions retained | Account and provider limits apply; no expiration observed for the test file | Work-to-Drive-to-Work tested | Selected repository |
| ChatGPT Library | Search and materialization supported for accessible files | No confirmed direct Codex read path for the missing packages | Private Library controls | Platform-managed; file IDs and surface visibility matter | Search tested, package recovery failed | Secondary handoff surface only |
| GitHub repository | Direct connected access | Direct connected access | Public in this repository | Git history and repository size constraints | Tested for metadata and code | Small eligible metadata and public derived products only |
| GitHub release assets | Public download | Public download where network permits | Public | Release lifecycle; public redistribution | Not used for private data | Eligible public products only |
| GitHub Actions artifacts | Workflow-dependent | Download route exists, but artifact retention expires | Repository access controls | Expiring retention; unsuitable as archive | Not used | CI evidence only |
| Existing Cloudflare storage | No confirmed free private storage path in this assignment | Not tested | Configuration dependent | Billing and quota risk | Untested | Do not use without explicit verification |
| Direct authoritative reacquisition | Reproducible from source when source is available | Environment and allowlist dependent | No private archive transfer | Source availability and revisions vary | Not a package repository | Fallback for eligible public data |

## Recommendation

Use private Google Drive as the authoritative private research repository, GitHub as the versioned control plane for schemas, scripts, registries, and eligible compact public products, and direct authoritative reacquisition as a reproducibility fallback. Do not use GitHub Actions artifacts or a browser application as scientific archive storage.

The selected architecture remains zero recurring cost based on the observed account connection. No billing, paid plan, trial, or automatic overage was activated.

