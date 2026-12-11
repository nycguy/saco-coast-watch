> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Second-Pass Review, Risks and Readiness

## Falsification findings

High: original acquisition code read only12MB and silently truncated the history response. Fixed to50MB with explicit cap rejection; complete archive parsed before science results. Original timestamped transport evidence is not proof of complete parsing. High: HTTP200 NERACOOS response was HTML; catalog does not claim verified dataset. High: OFS recent data were retrospective; removed from advance forecast analysis. High: alternate USGS query returned old records; excluded from current conditions. Medium: environment supplied Playwright1.62 despite repository pin1.60; isolated pinned validation environment requested. Medium: prior UI reference is marketing-oriented; design selection remains provisional.

These corrections are an internal second pass, not a complete independent scientific/architectural/product/UI quality review. Still required: full source catalog verification including licenses/coverage, actual forecast-grid subset, repeated bounded river acquisition and stage datum, exhaustive interaction audit, independent wave validation, event dossiers beyond January, quota/account reconciliation, imagery rights and prototype task/accessibility review. Do not mark the assignment complete because this document exists.

## Owner decision register

D-001: rights and selective camera retention policy, blocked pending source-owner permission.
D-002: notification email eligibility and free caps, blocked pending verified account limits; no paid upgrade.
D-003: location launch set and semantics, proposed seven profiles with no unvalidated local estimates.
D-004: history storage and archival lifecycle, requires repository growth measurements.
D-005: pursue research partnerships/calibration for estuary/nearshore models, optional separate research scope.

## Risk register

RAID-001 scientific: geographic/datum transfer can mislead; hard contract and independent validation gates.
RAID-002 operations: feed failure/HTML changes; semantic validation, source state and LKG.
RAID-003 cost: Git history/imagery/traffic growth; measured budgets and rights-cleared retention.
RAID-004 privacy: public archives must never include subscriber/device tokens or user property locations.
RAID-005 delivery: retries/dedup/quiet hours may suppress or repeat messages; deterministic replay before release.
RAID-006 UX: long page and nested disclosures; task testing and legacy deep-link regression.
RAID-007 evidence: single retrieval cannot establish uptime/cadence/CORS reliability; repeat observations required.
RAID-008 governance: reliability cohort remains collecting; research commits must not dispatch production-writing workflows.

## Readiness standard

Ready means data, science, integration, tests, cost and acceptance all demonstrated; a design alone is insufficient. Readiness CSV is conservative and records explicit gates. No classification grants production authorization. Entire next-generation project is **not ready for implementation** at this checkpoint.
