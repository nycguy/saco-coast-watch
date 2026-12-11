# Dependency-Aware Roadmap and Prepared Implementation Prompts

These prompts were not executed. They do not grant production deployment authorization. Every future sprint starts from latest main and current operational state, not this possibly aged research checkout.

| Sprint | Scope and proposed files | Dependencies and acceptance | Estimate |
|---|---|---|---|
| S1 | Existing sea-state discovery; compact threshold/source copy; manual data-refresh recovery; index.html, css/, js/marine.js, disclosures.js, app.js, header-weather.js | No new science/source/scheduler/subscriber changes; retained controls/deep links, source age, six-width/keyboard and full baseline regression; shell-only rollback | 5–8 engineer-days |
| S2A | Public location registry and original ANZ154 text; new profile/adapter modules and fixtures | Verified public reference points/zones; no guessed Camp Ellis geometry/exposure; optional pack failure isolation; original-text fallback | 4–7 days |
| S2B | Full issued point archive and capture-health; proposed scripts/archive_forecasts.py, run indexes/schemas | True issuance, station/datum equivalence, complete subset retrieval, capture-kind and byte budgets; no accuracy claims | 5–10 days after gates |
| S3 | Display-only unified native-time outlook; proposed outlook-model/view adapters, chart/briefing/css | Native interval/DST/gap/horizon/conflict tests; separate point lanes; optional reader before producer; classic chart/table preserved | 7–12 days |
| S4 | Searchable sourced history and historical shoreline context; dossier/index reader, map overlay | Real evidence/proxy/date/attribution, lazy budgets and no copied unlicensed media; malformed geometry/keyboard fallback | 4–8 days |
| S5 | Upstream Cornish context; USGS/NWPS adapters, profile/outlook lane | Repeated latency/qualifiers, bounded/paginated requests, sentinels, station gage datum; no estuary prediction | 3–5 days |
| S6 | Notification location/categories/quiet hours; alerts/src/, additive 0006 migration proposal, push UI/SW | Coverage, actual quota/fairness replay, synthetic migration, auth/dedup/retry/expiry/sound preservation; separate Worker release | 6–10 days after gates |

S1 is the smallest independent release. S2B does not block S2A/S4/S5. Live beach advisories, extended camera retention, wave energy/runup, inundation and compound models remain gated research/permission streams. The bounded product envelope is 34–60 engineer-days, excluding external waiting and advanced modeling. Current source gates make an exact schedule inappropriate.

## S1 — Paste-Ready Prompt

```text
Implement only the approved SacoCast S1 discovery and clarity scope from docs/next-generation/completion/25-Roadmap-and-Implementation-Prompts.md. Inspect latest main, AGENTS.md, PROJECT_STATE.json, current reliability validation and workflow triggers. Create an isolated implementation branch. Do not deploy, dispatch production-writing workflows or send notifications without subsequent owner authorization.
Expose existing 44007 significant wave height, period, direction and water temperature in the first Sea Conditions disclosure, preserving offshore labels and per-field source time. Consolidate repeated long threshold/January 2024 copy through shared accessible links while retaining short Portland/datum labels beside values. Preserve chart, table, calendar, CSV, alerts, camera controls, saved preferences, canonical URLs and deep links. Replace full-page manual refresh only if bounded data refresh preserves throttles, atomic whole-publication activation and LKG recovery. Retain an explicit recovery path. No new sources, risk classifications, subscriber migration, scheduling or UI framework.
Modify the smallest existing HTML/CSS/JS modules. Add missing/stale, field-time, keyboard/disclosure/deep-link and all-six-width checks. Run bash scripts/validate-local.sh with pinned dependencies, inspect artifact allowlist and independently challenge the diff. Commit a reviewable change with exact tests, limitations and shell-only rollback. Prepare the PR description; stop before production deployment.
```

## S2A — Paste-Ready Conditional Prompt

```text
Implement S2A only after its source/profile gates are approved. Inspect current repository instructions and create an isolated branch. Use verified Maine beach reference points and sampling-site IDs, exact NWS grid/zone discovery, and original ANZ154 CWF text with source issuance and native intervals. Keep Camp Ellis coordinates null until authoritative geometry is established. Do not infer local surf, advisory status, shoreline coefficients or property impacts. Add a versioned public registry and optional view/pack without changing required publication activation. Test wrong-zone, missing/ambiguous CWF, stale/HTML responses, source attribution, six widths, keyboard, and full existing regression. Prepare independently deployable reviewed commits and rollback; no production release or real notifications without subsequent authorization.
```

## S2B — Paste-Ready Conditional Prompt

```text
After genuine issuance, station/datum equivalence and full subset gates pass, implement bounded full issued point-run retention using the proposed forecast-run schema. Preserve nominal cycle, actual issue/publication, first capture, valid times, raw hash and capture kind. Add archive health only, no accuracy scores. Reject late/retrospective captures from operational cohorts. Test missing issue, horizons, duplicates, identities and byte caps. Reader and collector changes must be independently reviewable; retain all prior references and do not delete Git history. Run required regression and prepare stop/rollback instructions. No deployment authorization is implied.
```

## S3 — Paste-Ready Conditional Prompt

```text
Implement display-only native-time coastal outlook after approved interval/publication contracts. Separate Portland observation/tide/model, Camp Ellis official total water, regional marine/point weather, upstream river and official alert lanes. Keep classic chart/table/CSV and existing routes. Do not average conflicting products, extrapolate horizons, sum wave heights into water or introduce risk scores/notifications. Roll out optional reader before producer. Test DST, stale/missing/gaps/conflicts/horizons, cross-revision hashes, LKG/offline, keyboard tables and six widths, then full regression. Prepare reviewed commits and feature-flag rollback; no production deployment without owner authorization.
```

## S4 — Paste-Ready Conditional Prompt

```text
Implement lazy yearly event indexes and versioned dossiers from actual retained evidence. Preserve evidence roles, source hashes/URLs, fixed windows, capture completeness and corrections. Add MGS historical shoreline proxy/date/attribution as a separate non-inundation overlay. No historical forecast reconstruction or unlicensed imagery. Test search/filter/empty/malformed data, byte budgets, geographic scope and keyboard fallback; run full regression. Prepare independent release/rollback plan without production writes.
```

## S5 — Paste-Ready Conditional Prompt

```text
After latency and qualifier gates pass, add upstream Saco River at Cornish discharge/stage context. Use canonical USGS OGC v1, bounded UTC queries, allowed-host next links, deduplication and explicit page/byte budgets; preserve provisional flags. Keep station gage datum distinct from MLLW, and reject NWPS -999/not-current forecasts. Test empty/stale/invalid/duplicate pages, wrong station/datum and partial outages. Do not predict Camp Ellis/estuary conditions from upstream values. Run full regression and prepare source-flag rollback; no production release authorization implied.
```

## S6 — Paste-Ready Conditional Prompt

```text
After verified location coverage, free-plan headroom and volume/fairness gates pass, implement additive preference v2 on synthetic D1 rehearsals first. Preserve legacy metrics, channels, sound, VAPID and device/subscriber identity. Add explicit quiet hours with IANA/DST policy, expiry, location/category selection, durable idempotency and hard global budgets including retries. Test provider failure isolation, authentication/origin, duplicate suppression, missing-source nontermination, migration count/hash preservation and rollback compatibility using mocked providers only. Separate UI and manually gated Worker releases; never export subscribers or send production notifications during implementation testing. Prepare reviewed commits/preflight/rollback and seek subsequent production authorization.
```
