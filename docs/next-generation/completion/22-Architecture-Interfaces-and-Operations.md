# Implementation-Level Architecture and Operations

## Existing and proposed boundaries

Existing source is framework-free static Pages, browser-direct NOAA/NWS, independent data-delivery immutable commits, authoritative Gitref discovery, SHA256 verification, atomic activation and whole-publication LKG; coastal-history and ops-validation are separate branches; Cloudflare Cron/dispatch backup schedule acquisition; Worker/D1 handles notifications. Preserve this architecture and every production URL. No research path is added to production copy lists.

New modules are incremental: source adapters produce normalized measurements; profile registry owns applicability; outlook aligner renders native intervals on common time; archive writer retains genuine runs; event index/dossier reader loads lazily; optional-source status never blocks base observation/alerts. A source-validator cannot silently repair unknown units/datums/geography.

```mermaid
flowchart TB
 subgraph Acquisition
 Cron[Existing Cloudflare Cron/Dispatch] --> Jobs[Existing GitHub Standard Runner]
 Public[Authoritative Public Sources] --> Jobs
 Jobs --> Base[Existing Required Publication]
 Jobs --> Optional[Versioned Optional Pack]
 Jobs --> Runs[Bounded Forecast Runs and Event Index]
 end
 subgraph Browser
 Shell[Unchanged Pages URL] --> Discovery[Exact Revision Discovery]
 Base --> Discovery
 Optional --> Check[Optional Pack Integrity and Base Compatibility]
 Discovery --> Stage[Stage Complete Required Bundle]
 Stage --> Atomic[Atomic Activation / Whole LKG]
 Check --> Views[Scoped Optional Views]
 Atomic --> Views
 Runs --> Lazy[Lazy Historical Reader]
 end
 subgraph Notifications
 Worker[Worker Cron and Device API] <--> D1[(Private D1 State)]
 Public --> Worker
 Worker --> Providers[Push / Capped Email]
 end
```

```mermaid
flowchart LR
 SourceBranch[Reviewed Main Code] --> Build[Allowlisted Pages Artifact]
 Build --> Pages[Existing GitHub Pages URL]
 DataBranch[data-delivery immutable revisions] --> CDN[Raw Immutable Content]
 HistoryBranch[coastal-history bounded history] --> CDN
 ValidationBranch[ops-validation records] --> Owner[Read-only Operational Review]
 CDN --> Client[Browser]
 Client --> Worker[Existing Cloudflare Worker]
 Worker --> D1[(Existing D1)]
```

## Publication/API contract

Keep required manifestv1/eight-dataset activation unchanged during reader rollout. Optional pack is independent, versioned and references base_revision+supplement_revision, generation time, per-dataset hash/bytes/status/reason. Reader accepts only exact compatible base identity and all optional pack hashes before activating that pack; base stays usable if pack missing/corrupt. Optional dataset failure yields status/unavailable envelope, never fabricated empty “all clear.” A later unified manifestv2 is an alternative only after dual-reader compatibility tests; no producer-first schema change.

GET immutable runs/{product}/{geographic_id}/{run_id}.json returns forecast-run schema; indexes list exact hashes, bytes, horizon and capture kind. GET events/{year}.json compact index; GET events/{id}/{revision}.json dossier. GET locations/v1.json public metadata only. No arbitrary-location property endpoints. Unit schema compatibility is major-versioned; additive unknown fields require explicit permissive policy, not accidental acceptance. The proposed schemas currently use additionalProperties=false and therefore require coordinated major/minor validation changes.

## Optional failure sequence

```mermaid
sequenceDiagram
 participant C as Browser
 participant B as Base Publication
 participant O as Optional Pack
 participant L as Local Cache
 C->>B: Discover and stage exact immutable revision
 C->>C: Verify required hashes/schema
 C->>L: Activate complete base and save LKG
 C->>O: Fetch compatible supplemental manifest
 alt Supported and hashes valid
 C->>C: Activate optional pack as one unit
 else Missing/corrupt/stale/incompatible
 C->>C: Keep base; show optional unavailable/age
 end
```

## Security/privacy, recovery and migration

Allowlist source, redirects and USGS next-link hosts; cap bytes, rows, durations/pages and retries. Treat source text as untrusted; use textContent, safe URL schemes and original official links. No HTML/email/device tokens in public archives. Research contact/owner fields were stripped from beach/source metadata; retained metadata records original and minimized-body hashes. Coarse public location IDs only; no street addresses, property subscriptions or location telemetry.

Preferencesv2 adds public location/category/quiet-hours fields while retaining legacy metrics, channels and sound. Proposed migration0006 is additive: new pref_version/json optional fields or a separate table with existing device foreign key and indexes; do not alter subscriber identity, re-enroll devices or regenerateVAPID. Reader defaults existing event categories and sound exactly as today. A no-op migration rehearsal on anonymized synthetic schemas proves counts/hash preservation; production preflight is separate owner-authorized work. Never export real subscriber rows for research.

Notification queue proposed primary idempotency(device,channel,event,category,meaningful_revision); persist attempted/accepted/expired/failure separately. Platform acceptance is not device delivery. Quiet hours use IANA zone and DST policy, expiry checked before send, explicit category exception; no automatic override of saved sound. Unavailable source cannot end event. Provider timeout leaves retryable item; permanent gone disables only that endpoint. Email cap exhausted defers/drops optional summaries with status; it never activates billing.

Rollback: shell/module feature flag disables new optional views; prior base reader works unchanged. Optional publication failure rolls back optional pack only; no mixed hashes or revision. Archive writer can stop without deleting prior runs. Additive migration remains readable by prior Worker; release rollback never drops subscriber data. Integrity/cache corruption uses whole verified LKG with age; storage quota failure retains in-memory view with warning, not all-clear. Preserve actual failed operational samples and production scheduling. Deployments remain reviewed Pages release and separately manual Worker release after preflight, with exact production artifact/live checks; research never dispatches them.
