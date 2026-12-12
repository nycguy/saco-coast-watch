# UX-002 Test Report

**Run date:** 2026-12-12  
**Harness:** `tests/ux002_browser.py`  
**Runtime:** local Python HTTP server, pinned Playwright Chromium v1234, axe-core 4.10.2 loaded test-only from a temporary environment  
**Production access:** none

## Automated results

The complete UX-002 browser run passed for all three prototypes:

- `Signal Board`: 517–614 ms local network-idle timing across runs.
- `Coastal Atlas`: approximately 539–589 ms.
- `Evidence Ledger`: approximately 540–571 ms before the historical table/chart expansion.
- Six widths per prototype: 320, 375, 390, 430, 768 and 1440 CSS pixels.
- No horizontal overflow at any target width.
- Full-page desktop and mobile screenshots captured for all three alternatives.
- axe-core: zero critical, serious or moderate violations on all three initial rendered views. A minor ARIA role issue found during iteration was removed before the final run.

## Interaction coverage

| Prototype | Verified interactions |
| --- | --- |
| Signal Board | Outlook navigation, source dialog open/close, stale-state rehearsal, local monitor preference |
| Coastal Atlas | Map-failure fallback, text-first feature list, history view |
| Evidence Ledger | Historical event selection, fixed comparison-window control, monitor view |

## State coverage

Each prototype includes a visible state rehearsal strip for stale, missing, map-failure and offline behavior. The common data adapter also renders explicit unavailable state for the inherited alert, river and camera records. Current, expected-later, observed, official-forecast, research-only and source-native labels are kept distinct.

## Manual review still required

- Physical iPhone Safari safe-area behavior.
- VoiceOver rotor, focus order and modal announcements on iOS.
- 200% and 400% zoom review on a real browser/device matrix.
- Forced-colors/high-contrast review.
- Representative participant comprehension and task completion.
- Owner decision on the default or hybrid direction.

The automated scan is evidence of this checkpoint only; it is not an accessibility conformance certification.
