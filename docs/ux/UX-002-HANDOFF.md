# UX-002 Prototype-Ready Handoff

## Scope

Build three isolated working alternatives from [DESIGN-CONCEPTS.md](DESIGN-CONCEPTS.md), using the existing Campaign IV contracts and representative actual data where available. Do not change production or merge to Campaign IV. The prototype must remain independently navigable and visibly labeled as research.

## Implementation constraints

- Start from the Campaign IV branch contracts, not a new framework or a fork of production.
- Keep framework-free HTML/CSS/JS unless a tested, justified exception is approved.
- Reuse actual data fields from `historical-catalog.json`, `forecast-archive.json`, `geographic-context.json`, `usgs-camp-ellis.json`, `coastal-alerts.json`, `wind.json` and eligible location products.
- When an actual source is unavailable, use a clearly marked fixture with `fixture: true`, `source_status: not_checked` and visible “Design fixture” text. Never invent an observation or official forecast.
- Keep the product name provisional. Do not change SacoCast production branding.
- No paid API, paid asset, account credential, telemetry, third-party analytics or unbounded remote asset.

## Build slices

| ID | Slice | Complexity | Acceptance |
| --- | --- | --- | --- |
| U2-01 | Fixture adapter and provenance contract | M | Actual versus fixture state rendered distinctly; missing/stale/malformed cases deterministic |
| U2-02 | Shared shell, location header and current status | M | Current-first hierarchy and all target widths |
| U2-03 | Concept A Signal Board | M | Current/outlook/history task navigation and source drawer |
| U2-04 | Concept B Coastal Atlas | L | Map plus list fallback, layer groups, feature sheet |
| U2-05 | Concept C Evidence Ledger | M | Timeline, fixed windows, forecast evolution and table |
| U2-06 | Chart/table primitives | M | Role line styles, keyboard selection, units/datum, gaps |
| U2-07 | Accessibility and visual harness | M | Playwright, axe-core, screenshots and manual test checklist |
| U2-08 | Owner review package | S | Same task script, screenshots, known limitations and decision questions |

## Proposed page/state mapping

| Shared component | Current | Outlook | History | Map | Science | Monitor |
| --- | --- | --- | --- | --- | --- | --- |
| Location Header | Yes | Yes | Yes | Yes | Yes | Yes |
| Current Status Band | Primary | Compact | Context | Compact | Context | Compact |
| Evidence Row | Primary | Primary | Detail | Feature detail | Inputs/outputs | Threshold preview |
| Coastal Timeline | Optional | Primary | Primary | Optional | Scenario | Optional |
| Map Shell | Mini context | Optional | Event location | Primary | Scenario layer | Saved locations |
| Source Drawer | Yes | Yes | Yes | Yes | Required | Yes |

## Owner decision points

1. Select a default concept or authorize a hybrid after reviewing all three.
2. Confirm initial public location profiles and whether saved locations remain coarse/public only.
3. Confirm whether research-only scenario panels belong in the first prototype or a later spike.
4. Confirm camera retention/rights scope before designing archive-heavy views.
5. Confirm that no component implies property-level flood depth, road safety or local runup without qualification.

## Compatibility with later engineering

The approved UX-002 direction can be applied to ENG-005/Campaign V through a separate integration branch. Use shared data contracts and adapters; do not cherry-pick visual files directly into Campaign IV. First compare selected component IDs against existing element IDs, deep links, test selectors and notification settings. Integration must preserve current production route behavior and add regression tests before any deployment authorization.

