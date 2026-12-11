> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Technical Architecture and Data Contracts

Preserve static Pages shell, browser-direct NOAA/NWS requests, Cloudflare Cron dispatcher, GitHub repository-dispatch backup, independent data-delivery branch, immutable commit revisions, SHA-256 validation, atomic browser activation and whole-publication LKG. Keep durable coastal-history and ops-validation independent. Worker/D1 remain notifications/control only; no per-visitor all-source proxy.

```mermaid
flowchart LR
 Sources[NOAA / NWS / NDBC / Approved Sources] --> Collectors[Existing Python Collectors]
 Cron[Cloudflare Cron] --> Dispatch[GitHub Dispatch]
 Dispatch --> Collectors
 Collectors --> Revision[Immutable Revision + Manifest Hashes]
 Revision --> Browser[Browser Staging and Integrity Check]
 Browser --> Activate[Atomic Whole-Publication Activation]
 Activate --> LKG[Last-Known-Good Cache]
 Sources --> Direct[Existing Browser-Direct Sources]
 Direct --> Browser
 Collectors --> History[Durable History Branch]
 Pages[Static Pages Shell] --> Browser
 Worker[Notification Worker] <--> D1[(D1 Preferences / State)]
 Sources --> Worker
 Worker --> Delivery[Email / Push Providers]
```

```mermaid
sequenceDiagram
 participant B as Browser
 participant G as Authoritative Git Ref
 participant I as Immutable Assets
 participant L as Local LKG
 B->>G: Discover revision (throttled)
 G-->>B: Exact commit identity
 B->>I: Manifest and assets at same revision
 B->>B: Schema, SHA-256, source time and identity checks
 alt Complete verified publication
 B->>L: Store whole publication
 B->>B: Activate atomically
 else Missing/corrupt/incompatible
 B->>L: Restore complete verified revision
 B->>B: Label degraded and age; never mix revisions
 end
```

Deployment boundary: research files only under docs/next-generation; existing Pages artifact copy list excludes this path. No additions to production workflows or service bindings. Proposed code later ships through existing manually reviewed source/Worker release gates; no research branch manual dispatch.

Normalized record: schema_version, source_id, product_id, station_or_grid_id, location_applicability, variable, value/null, unit, datum/null, reference_epoch/null, quality_flags, issued_at/null, valid_at, acquired_at, revision, provenance_url, raw_sha256, status, reason. Observations cannot have invented issue time; forecasts must retain it. Forecast interval records additionally have start/end and source textual range; no midpoint conversion as fact.

Location: stable ID, authoritative geometry/version, centroid uncertainty, regional station, local official forecast point if any, NWS zones/grid discovery record, shoreline geometry method, exposure status, cameras with rights, monitoring season and links. Event: stable ID, lifecycle, geographic scope, fixed window, source claims, evidence roles, correction history, capture coverage, observed/forecast summaries.

Proposed archive interface GET immutable /runs/{product}/{station}/{issue}.json, index references exact sha256/bytes/content type/time bounds. Data addition is versioned; legacy consumers keep existing datasets. Stage optional marine/location datasets behind feature flags only after contract tests, defaulting to unavailable; do not fail the eight-dataset base publication for an optional experiment. Separate scientific applicability from checksum integrity.

Security: source URL allowlist, bounded response/row/parse limits, no arbitrary user URL fetch; textContent for external text; sanitize attribution links and CSP-compatible embeds; never store addresses or precise user properties; keep push endpoint/control credentials out of public archives/logs. Subscription locations use public coarse profile IDs. Rate-limit preference/test APIs; mock providers for validation. No new telemetry without explicit privacy design.

Recovery: timeout retains age-marked LKG; schema/checksum mismatch rejects whole candidate; source outage preserves explicit missing state; browser quota failure degrades without hiding warning text; expired push endpoint disables that device only; email failure does not block push. Rollback by feature flag/shell revision through reviewed release, not rewriting published history. Leave additive D1 fields readable by prior Worker until rollback window expires. Never rollback live ops-validation observations.

Alternative: full Worker proxy risks 100k/day and CPU quotas; SPA framework rewrite introduces migration cost without measured benefit; full grid/model execution exceeds proven operational envelope. Revisit only with benchmarks demonstrating material value.
