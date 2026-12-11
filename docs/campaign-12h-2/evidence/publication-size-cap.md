# Publication size-cap evidence

`js/publication.mjs` now rejects an independent dataset response over 4 MiB and an assembled publication over 12 MiB before SHA-256 validation/activation. The cap is a bounded client-resource safeguard; it does not replace source-side quotas, request backoff, or Git history controls. `tests/publication.test.mjs` includes an oversized-response regression, and publication/data-delivery reliability tests passed after the change.
