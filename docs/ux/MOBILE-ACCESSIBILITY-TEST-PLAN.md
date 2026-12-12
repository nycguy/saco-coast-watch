# Mobile, Accessibility, Visual Regression and Usability Test Plan

## Target

UX-002 targets WCAG 2.2 AA, but a clean automated scan is not conformance evidence. Test the full product at 320, 375, 390, 430, 768 and 1440 CSS pixels, with desktop and iPhone-first layouts. Add physical iPhone Safari/VoiceOver before owner acceptance.

## Automated checks

| Area | Tool/evidence | Required cases |
| --- | --- | --- |
| Behavior | Existing pinned Playwright, currently 1.60.0 in SacoCast evidence | All three concepts, task navigation, back/deep links, disclosures, sheets, chart point selection, table view, alert expansion, map fallback, settings persistence. |
| Accessibility | axe-core dev-only, pinned exact revision in qualification record | WCAG 2.2 A/AA scan after each major state; record violations, incomplete results and exclusions. |
| Visual regression | Playwright `toHaveScreenshot` with fixed data/time/font fixtures | Landing/current, active alert, stale/missing, 24h chart, history compare, map/list fallback, notification form at all target widths. |
| Artifact | Repository artifact checker | Referenced CSS/JS/data/icons/fonts and prototype fixture assets exist; no accidental production route or paid network dependency. |
| Performance | Playwright timings and bundle accounting | First meaningful current status before lower-priority map/history; measure 4G-throttled and no-map cases. |

## Manual interaction checks

- Keyboard only: skip link, task navigation, tabs/segments, disclosures, dialogs/sheets, chart selection, table, map/list fallback, Escape and focus return.
- Browser zoom/text enlargement: 200% and 400%; no loss of meaning or horizontal overflow.
- Screen reader: VoiceOver on physical iPhone Safari, NVDA or equivalent desktop, headings, landmarks, status live regions, source badges, chart/table parity, map feature list and alert timing.
- Touch: 44px targets, safe-area insets, sheet drag optional but never required, no hover-only content.
- Visual: contrast, forced colors/high contrast, color vision simulation, shape/pattern/text hazard distinctions.
- Motion: reduced-motion preference, in-app motion disabled, no flashing, no autoplay audio/video.
- Network: offline cached view, slow response, timeout, HTTP failure, malformed JSON, stale source, missing layer and blocked map tile.

## Usability test script

Recruit a small representative set before final selection: a local coastal resident, a recreational mariner or beach user, a data-literate researcher, a public-safety or municipal user if available, and one participant using an assistive technology. Do not treat internal review as participant evidence.

Use the same script for Concepts A, B and C:

1. Tell me whether conditions are concerning now and why.
2. Find the next 24-hour water or coastal change.
3. Determine whether a displayed value is observed, official forecast, tide prediction or model guidance.
4. Find a captured historical event and explain its coverage limits.
5. Find the map or geographic context and recover when the map is unavailable.
6. Open a full official alert and return to the summary.
7. Configure a notification without saving an unintended private location.

Capture completion, time, wrong turns, confidence, comprehension of source roles and severity, and qualitative trust. Do not optimize only for speed; scientific interpretation is the success criterion.

## Baseline and release gates

Baseline screenshots use deterministic fixture data, frozen `2026-01-15T12:00:00Z` test time, pinned browser, local fonts and no external tiles. Live-source screenshots are supplementary and never update baselines automatically. Review any diff as a design decision.

UX-002 cannot be accepted until: zero unreviewed critical axe violations; all P0/P1 keyboard and mobile flows pass; chart/table and map/list equivalents pass; 200%/400% text remains usable; manual iPhone and VoiceOver evidence exists; and participant comprehension results are recorded. Physical iPhone behavior is currently unverified and remains an explicit blocker.

