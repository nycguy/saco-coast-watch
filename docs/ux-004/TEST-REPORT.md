# UX-004 test report

## Automated result

Run from the repository root:

```text
node --test tests/ux004_unit.mjs                         PASS · 5/5
PLAYWRIGHT_BROWSERS_PATH=/workspace/.cache/ms-playwright \
  python3 tests/ux004_browser.py                         PASS
```

The browser suite used Playwright-managed Chromium v1234 / Chrome 151.0.7922.34 and the pinned axe-core 4.10.3 script.

## Coverage

- Responsive no-horizontal-overflow checks at 320, 375, 390, 430, 768 and 1440 CSS px.
- Signal → Outlook navigation with separate water/wave evidence roles.
- Atlas vector rendering, layer controls and text-first map fallback.
- Ledger event selection and category-versus-maximum severity presentation.
- Science research-only boundary.
- Monitor local preference persistence without notification permission or delivery.
- Source dialog open/close path.
- axe-core: zero critical, serious or moderate violations on the assembled initial view.
- Network-idle load timing: 0.8 seconds in the final run.

Final captured document heights were 2771, 2474, 2418, 2381, 2211 and 1786 px at the six widths respectively. See the machine-readable browser report for the exact run record.

## Regression cases

`tests/ux004_unit.mjs` verifies:

1. water level and wave height stay separate physical variables;
2. Portland thresholds are scoped to station `8418150` and MLLW;
3. episode category is not overwritten by maximum severity;
4. missing observations create discontinuous segments;
5. stale, unavailable and malformed source states stay explicit.

## Not claimed

No physical-device, VoiceOver, participant, production, notification-delivery or scientific-model acceptance claim is made by this report.
