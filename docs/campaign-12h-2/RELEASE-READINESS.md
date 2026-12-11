# Campaign II release readiness

Status: **not release-ready**.

The branch is a development candidate only. The protected production acceptance cohort began at `2026-12-10T02:00:52Z` and must reach its earliest completion at `2026-12-13T02:00:52Z`. Campaign II does not reset, shorten or interpret that cohort. Separate owner authorization is required before any merge or deployment.

Before release, reconcile with current `main`, inspect the final operational-validation assessment, rerun the complete prescribed suite, build and inspect the assembled artifact, perform live read-only verification, and use the existing immutable publication/LKG rollback procedure. Worker/D1 changes require their existing guarded manual workflow and must not be bundled with a Pages-only release.

Rollback: stop the new release workflow, restore the last known-good immutable application/data publication using the existing repository-discovery and SHA-256 verification procedure, confirm the whole publication is coherent, and independently verify the live URL. Do not mix datasets from different publications.
