> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# UI/UX Design and Prototype Scope

Reviewed approved framework UI review and prior UI/UX Pro Max artifacts. The generated reference categorized the product as Agriculture/Farm Tech with a marketing showcase pattern; this is not evidence supporting operational coastal UX. No new external skill scripts executed.

Tasks: read current conditions; find next meaningful window; distinguish official warning and application context; inspect a chosen coastal location; review imagery/history; manage notifications. Existing phone capture retains useful science context but forces long scrolling and hides sea state and tides/maps in disclosures.

Alternatives: (A) retain long page with better sticky section links: lowest regression risk, weakest task separation; (B) five-item bottom navigation: reachable but competes with browser/PWA safe areas, labels and camera controls; (C) compact top task navigation plus persistent location and event banner: supports deep links, desktop/phone and existing patterns. Provisional selection C, pending task testing, not an evidence-backed usability winner. Test A and C with same tasks before implementation. No wholesale layout/framework rewrite justified.

Prototype uses existing dark coastal/teal identity, Proper Case, high-contrast text, explicit source scopes, focus outlines, large controls, native disclosure and reduced motion (no animation). Scenario picker covers ten requested states as explicitly synthetic UI fixtures; tide and Camp Ellis chart series are actually retrieved samples with timestamps. No scenario represents an observed local flood event. Different scenarios change briefing status, warnings and source state without fabricating numeric scientific data.

Acceptance: <=3 taps from landing to tide/sea state/camera history; no horizontal overflow at 320/390/430/1366px; 44px intended target size; visible focus; no color-only hazards; keyboard navigation and history/back semantics; chart table alternative; live status announcements bounded; preserve all legacy features/deep links and settings. WCAG contrast audit and screen-reader/zoom/physical iPhone tests remain open. A prototype passing scripted overflow is not a completed accessibility audit.
