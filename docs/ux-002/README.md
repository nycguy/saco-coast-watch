# UX-002 · Interactive coastal platform alternatives

This is an isolated, development-only comparison lab for UX-002 on `research/coastal-platform-ux`. It does not replace or redirect the SacoCast production route and has no Worker, D1, subscriber, notification, schedule or deployment connection.

Open the prototypes from [the comparison index](../../ux-002/index.html) when served from the repository root:

- [Signal Board](../../ux-002/signal-board.html) — current-first operational console.
- [Coastal Atlas](../../ux-002/coastal-atlas.html) — map/list geographic intelligence.
- [Evidence Ledger](../../ux-002/evidence-ledger.html) — historical evidence and forecast evolution.

The prototypes use local, qualified development artifacts and existing Campaign IV products. Actual source roles remain distinct: NOAA CO-OPS observations, NWS official guidance, USGS source-native Camp Ellis observations, MGS historical shoreline proxies, and explicit unavailable alert/river/camera states. No missing value is changed to zero, and no beach impact, property depth, road safety or local runup is inferred.

## Run locally

```sh
python3 -m http.server 8765 --bind 0.0.0.0
```

Then open `/ux-002/index.html`. The app has no runtime package or network asset dependency.

## Verification

The browser evidence harness is [tests/ux002_browser.py](../../tests/ux002_browser.py). It runs the common interaction script, axe-core, six target widths, horizontal-overflow checks, local-load timing and full-page screenshots.

The generated evidence is in [docs/ux-002/evidence](evidence). Screenshots are review captures, not production acceptance evidence.
