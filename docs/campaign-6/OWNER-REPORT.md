# ENG-007 Campaign VI owner report

Date: 2026-12-12 UTC
Branch: `implementation/coastal-platform-campaign-6`
Base: `80a76641e1cfbc190c1d14704b51acd1d4478352` (ENG-006 Campaign V)
Implementation checkpoint: `a29b7f69ccd397ee84defcf49ab771e8362df9d6`
Boundary: isolated nonproduction development candidate; zero recurring cost

## Outcome

ENG-007 completed the feasible integrated engineering scope for the online-first PWA boundary. The Campaign V shell now has an explicit SacoCast manifest and icon set, Apple Home Screen metadata, minimal registered push service worker, safe notification click routing, install education, permission-state handling, public-location/category/severity/quiet-hour preferences, local test/disable/delete rehearsal, and deterministic notification contracts.

The implementation does not enroll a subscriber, contact the Worker/D1, expose VAPID material, send a real notification, alter schedules, change production, or claim physical-device acceptance. The service worker is push-only and does not cache coastal observations, forecasts, history or maps.

## Integrated handoffs

- ENG-006/Campaign V remains the application/data base. Existing historical, operational, impact and GIS products were consumed without reacquisition or wholesale branch merging.
- SCI-002 remains an independent research campaign. Its static source, provenance and limitation contracts are consumed where already qualified; dynamic bathymetry, datum conversion, calibrated inundation, wave/runup, exposure and forecast-skill claims remain gated.
- DATA-003 / ENG-005 counts remain preserved in the candidate: 937,688 unique Portland observations, 921,179 qualified observations, 942,480 astronomical predictions, 932,420 Camp Ellis timestamps, 98 threshold episodes, 54 descriptive clusters and 12 recovered archives.
- QA-001 is consumed as a partial checkpoint. This report does not relabel developer browser evidence as independent QA qualification.

## Implemented scope

| Area | Result |
| --- | --- |
| PWA identity | Stable `id`, standalone display, scoped start route, SacoCast name, ordinary/maskable 192/512px icons, Apple touch icon and linked manifest |
| Install journey | Monitor surface explains iPhone Safari Share → Add to Home Screen; browser `beforeinstallprompt` is captured and only used after a deliberate button action |
| Permission journey | No permission request on initial load; explicit enable action; granted, denied, unsupported and not-requested states are visible |
| Notification transport boundary | Minimal service worker registration, push payload validation, in-scope deep links, visible notification metadata, `renotify:false`, sound option and fallback behavior |
| Preference contract | Public registry locations only; official alert, observed water and qualified forecast categories; minimum severity, lead times, quiet hours and critical override fields |
| Lifecycle rehearsal | Deterministic local test fixture, local disable and local state deletion; no OS notification or backend request |
| Current-data truth | Existing no-store publication fetch, SHA-256 manifest verification and whole-publication LKG behavior retained; click payload marks `freshDataRequired` |
| Resource boundary | Artifact build remains offline-capable and bounded; 50 JSON/GeoJSON datasets are hashed; no new service, paid API or recurring schedule |

## Verification evidence

- Python: `python3 -m unittest discover -s tests` — **349 passed**.
- Node/Worker: `node --test tests/*.mjs alerts/test/*.test.mjs` — **265 passed**.
- JavaScript syntax: `platform/app.mjs`, `platform/controls.mjs`, `platform/data-contract.mjs`, `platform/push-sw.js` — **passed**.
- Offline artifact: `python3 scripts/build_platform_artifact.py --output /tmp/campaign6-artifact --offline` — **50 datasets**, manifest hashes and referenced assets verified by Campaign VI tests.
- Campaign VI contract/artifact tests: **4 Python tests passed**; notification controls: **9 Node tests passed**.
- Browser smoke: `tests/campaign6_pwa_smoke.py` passed at 320, 375, 390, 430, 768 and 1440 CSS pixels for Monitor, install education, no initial permission request, local test fixture, deep-link Outlook route and horizontal-overflow checks. It used the repository-managed Chromium executable `/workspace/.sacocast-tools/browsers/chromium-1223/chrome-linux64/chrome`, version `148.0.7778.96`, via the explicit launcher override because the environment's default pinned Playwright path was absent.
- Physical iPhone, Safari Home Screen, locked-device delivery, VoiceOver and Notification Center were **not tested** and remain owner-assisted gates.

## Qualification and release boundary

This is a verified isolated development checkpoint, not a release-ready or production-approved build. NOTIFY-003 backend qualification, NOTIFY-004 integrated release qualification, OPS-001 72-hour acceptance, physical iPhone evidence, GIS-005 exact AOI reproducibility, and scientific forecast/impact gates remain open. No merge to `main`, Pages deployment, Worker/D1 mutation, subscriber change, VAPID change, schedule activation or live push was performed.

## Reproducibility

```text
git switch implementation/coastal-platform-campaign-6
python3 -m unittest discover -s tests
node --test tests/*.mjs alerts/test/*.test.mjs
python3 scripts/build_platform_artifact.py --output /tmp/campaign6-artifact --offline
SACOCAST_BROWSER_EXECUTABLE=/workspace/.sacocast-tools/browsers/chromium-1223/chrome-linux64/chrome \
  python3 tests/campaign6_pwa_smoke.py --base-url http://127.0.0.1:8765/
```

The browser command assumes an HTTP server serving the built artifact. Its output is emulation evidence only.
