# UX-001 Owner Report

**Assignment:** UX-001, Next-Generation Coastal Platform UX Research and Design Strategy  
**Branch:** `research/coastal-platform-ux`  
**Baseline:** `5ecd98e79eec40d190abc4bfe5158beb4dbc7a73`  
**Research date:** 2026-12-12  
**Status:** Research checkpoint completed; UX-002 implementation handoff ready for owner review

## Executive result

UX-001 is complete as a research and design-strategy assignment. The deliverable is an evidence-based, prototype-ready specification for UX-002. It does not modify production, `main`, Campaign IV, Workers/D1, schedules, subscribers, notifications, or deployment workflows.

The central recommendation is a location-aware **decision console**: current conditions and official urgency remain first; a compact task navigator separates Outlook, History, Map, Science, and Monitoring; every value carries source role, time, unit, datum and freshness; complex science expands progressively. The proposed next-generation product stays independent of the existing SacoCast route and preserves its successful information and links.

The earlier atmospheric/glass Pro Max prototype is retained as an isolated experiment, not adopted as the product direction. Its strongest contribution is the warning against generic dashboard styling and the value of deliberate visual identity. Its generated category mismatch and animation tradeoffs make it unsuitable as an unqualified design authority.

## What was inspected

- Current production source and rendered interface at `nycguy.github.io/saco-coast-watch/`.
- Campaign IV source at `4175725806493806644e5b38c4150eb18bbc7f89`, including semantic HTML, modular JavaScript, CSS, data contracts, geographic/historical products and the 315-Python/261-Node test evidence recorded in `PROJECT_STATE.json`.
- The isolated `ui-prototype/` route and its prior UI/UX Pro Max validation record.
- The previous next-generation research branch at `05e191d6242e009c7842593190942a121ad23d37`, including the executive decision report, production audit, targeted findings, prototype direction and readiness limits.
- Live NOAA Coastal Inundation Dashboard and Windy interaction surfaces on 2026-12-12.
- Pinned or current public repositories and official documentation listed in [REPOSITORY-QUALIFICATION.md](REPOSITORY-QUALIFICATION.md).

## Deliverables

| Record | Purpose |
| --- | --- |
| [RESEARCH-EVIDENCE.md](RESEARCH-EVIDENCE.md) | Audit evidence, live observations, competitive research and source log |
| [REPOSITORY-QUALIFICATION.md](REPOSITORY-QUALIFICATION.md) | Exact revisions, licenses, adoption and rejection decisions |
| [CURRENT-UX-AUDIT.md](CURRENT-UX-AUDIT.md) | Current application/prototype findings and preservation matrix |
| [INFORMATION-ARCHITECTURE.md](INFORMATION-ARCHITECTURE.md) | Task model, navigation, page hierarchy and progressive disclosure |
| [DESIGN-CONCEPTS.md](DESIGN-CONCEPTS.md) | Three distinct visual and interaction directions and recommendation |
| [DESIGN-TOKENS.json](DESIGN-TOKENS.json) | Machine-readable foundation and semantic tokens |
| [COMPONENT-CATALOG.md](COMPONENT-CATALOG.md) | Reusable component and state specifications |
| [SCIENTIFIC-VIZ-RULES.md](SCIENTIFIC-VIZ-RULES.md) | Provenance, units, hazard, chart, map and scenario rules |
| [MOBILE-ACCESSIBILITY-TEST-PLAN.md](MOBILE-ACCESSIBILITY-TEST-PLAN.md) | WCAG 2.2 AA, iPhone-first, desktop, visual regression and usability plan |
| [UX-002-HANDOFF.md](UX-002-HANDOFF.md) | Prototype-ready implementation specification and backlog |
| [UX-002-ACCEPTANCE.md](UX-002-ACCEPTANCE.md) | Acceptance gates, owner decisions and test evidence required for UX-002 |
| [RESUME.md](RESUME.md) | Durable recovery record for the next session |
| [artifacts/ux-001-wireframes.svg](artifacts/ux-001-wireframes.svg) | Compact review artifact showing the three information structures |

## Findings that should drive UX-002

1. **Current-first is a scientific requirement, not only a usability preference.** A future alert or model panel must never push live observations and source state below the fold on phone.
2. **The current app has broad capability but weak task separation.** The long page contains conditions, briefing, water outlook, history, cameras, map, tides, sources and notifications. This is valuable coverage, but it makes the next action hard to predict.
3. **Source distinctions are a product asset.** Existing labels such as “NOAA gauge,” “NOAA Guidance,” “tide only,” Camp Ellis point scope, fixed windows and explicit limitations are worth preserving and making more consistent.
4. **Maps must degrade gracefully.** The live Windy audit displayed a WebGL failure banner. The new platform must provide a readable list, chart or table equivalent when tiles, WebGL or layer data fail.
5. **No third-party runtime design system is justified yet.** Use framework-free HTML/CSS/JS and existing contracts for UX-002. Borrow patterns from Calcite, USWDS and GOV.UK; do not add their bundles.
6. **MapLibre is an evaluated future option, not a replacement decision.** Existing Leaflet is working and already validated. A MapLibre spike should be separately measured against tile availability, accessibility, bundle size, low-end mobile, fallback and layer licensing.
7. **Unqualified dynamic modeling stays out of first-release UX.** Static research scenarios can be presented, but they must be labeled hypothetical or research-only and must not resemble operational forecasts.

## Actual verification and limitations

Research was verified by direct GitHub reads, current official web documentation, live rendered inspection and repository evidence. No prototype implementation was changed or deployed by UX-001. The live SacoCast page was observed in a loading/degraded source state, which was useful evidence for loading and unavailable-data states but is not a claim about normal source availability.

No physical iPhone, iOS Safari, VoiceOver, participant usability session or screen-reader certification was performed. Existing hosted and recorded Playwright evidence is not a substitute. Those are explicit UX-002 gates.

## Next executable task

UX-002 should build three isolated, working alternatives from this handoff using actual eligible Campaign IV data where the source is available and clearly labeled fixtures where it is not. It should test the same task script, widths and degraded states in all three alternatives. The owner should choose or revise a direction after reviewing the evidence. No design selection should be merged into Campaign IV without a separate authorization and compatibility review.

