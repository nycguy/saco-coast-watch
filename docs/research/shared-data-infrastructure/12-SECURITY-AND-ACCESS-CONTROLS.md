# Security and Access Controls

- Google Drive is the private repository. The folder was created in the connected user's Drive and no public or domain-wide access was added.
- Restricted research files remain private and are not copied to GitHub.
- The public GitHub branch contains metadata, schemas, scripts, tests, and explicit unavailable-package records only.
- No credentials, OAuth tokens, signed download URLs, or browser session data are stored in the registry.
- TLS verification remains enabled.
- Least-privilege connector access is preferred. The production browser has no Drive credentials and no private archive access.
- Drive file IDs are identifiers, not credentials. Access still requires authenticated permission.
- A retrieved file is staged, hash-verified, and only then extracted.
- Extraction rejects absolute paths, parent traversal, and symlink-like entries before writing files.

Any request to change sharing permissions, publish a private artifact, or expose a source archive requires explicit owner authorization and a licensing review.

