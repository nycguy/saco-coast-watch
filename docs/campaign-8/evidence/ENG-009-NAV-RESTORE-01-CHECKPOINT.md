# ENG-009-NAV-RESTORE-01 checkpoint

## Scope and provenance

- Assignment: `ENG-009-NAV-RESTORE-01` / Package 2 from the immutable queue at `ffb949e7cb517670894d8d9727ccf81ad84c9fae`.
- Independent scope review: `45c5f53928a4f03940dda1d80bc3db69ea6a8687`.
- Accepted Package 1 readback: `e4c24c7234007afd8e5d39d5df4a20ac3b13bca5`, using evidence/head `d3cfb6ba290326beab764ccfc8b3f69c0f2d8e18`.
- Exact implementation baseline before this package: `d3cfb6ba290326beab764ccfc8b3f69c0f2d8e18` on `implementation/coastal-platform-campaign-8`.
- Implementation commit: `08408919714e118df0149f32850f94c3d4cd26be`.
- Evidence commit: the commit containing this checkpoint; exact SHA is reported with the final fast-forward readback.
- Allowed product change: `platform/app.mjs` routing/navigation only.
- Allowed regression: `tests/campaign8_navigation_smoke.py`.
- No A11Y function, table behavior, dataset, manifest, style, scientific, service-worker, legacy-page, workflow, production, deployment, notification, or live-smoke change was made.

## Implementation

Query-form panel URLs are canonical. Legacy hash-form bookmarks remain supported when `?view=` is absent. In-app panel activation uses `history.pushState` for a different panel, preserves all existing query context (`location` and `event` included), removes a stale hash, and uses `replaceState` only to normalize same-panel legacy URLs without adding a history entry. `popstate` and `hashchange` resynchronize the visible panel and active navigation state.

## Validation

The offline candidate was assembled from the implementation commit and qualified before browser testing:

```text
python3 scripts/build_campaign8_candidate.py --offline --output /tmp/eng009-nav-candidate --commit 08408919714e118df0149f32850f94c3d4cd26be --branch implementation/coastal-platform-campaign-8
candidate_id=sacocast-campaign8-08408919714e
datasets=99

python3 scripts/qualify_campaign8_release.py /tmp/eng009-nav-candidate
status=qualified
```

Pinned browser receipt:

- Python `3.12.14` in the temporary user-local test environment.
- Playwright `1.60.0`, Chromium revision `1223`, Chrome for Testing `148.0.7778.96`.
- Node `v24.22.3`.
- `SACOCAST_LIVE_SMOKE` was unset.

Passed commands:

```text
node --check platform/app.mjs
python3 -m py_compile tests/campaign8_navigation_smoke.py
git diff --check

tests/campaign8_navigation_smoke.py --base-url http://127.0.0.1:8766/
PASS: canonical navigation, bookmarks, history, context, keyboard and focus at 390/1440

tests/campaign8_a11y_tables.py --base-url http://127.0.0.1:8766/
PASS: overflow focus/arrow behavior, fit-table tab exclusion, resize/rerender, and failing catalog control

tests/campaign8_final_readiness_smoke.py --base-url http://127.0.0.1:8766/
PASS: final readiness science interaction and responsive widths 320/375/390/430/768/1440

python -m unittest discover -s tests -v
Ran 410 tests ... OK

node --test tests/*.mjs alerts/test/*.test.mjs
tests 283
pass 283
fail 0
```

The navigation smoke exercised the actual assembled candidate entry point at 390 and 1440 CSS px: query precedence over a simultaneous hash, legacy hash bookmarks, invalid selectors, query-plus-panel reload, context retention, two distinct Back/Forward transitions, same-panel no-duplicate history, active link state, keyboard activation, and focus restoration.

## Bounded corrective turn

- Independent Package 2 review: `0fcd09ebcebf53cd61be7a9fbe82887fcb9564dd`.
- Corrective baseline and required remote head: `bc2f61fa4ecdd0acb33565fa815c44292fd3cbab`.
- Pre-edit readback: local `HEAD` and remote `implementation/coastal-platform-campaign-8` both matched that SHA; the target-branch open-PR search returned no results.
- Corrective commit: the new fast-forward commit containing this test/evidence update; its exact SHA is reported with the final remote readback.
- Product code was not changed. Only this regression test and this checkpoint were changed.

The regression now opens a separate browser context, activates Science from a query-plus-hash bookmark, records the resulting canonical URL, performs `page.reload()` against that exact URL, and asserts the restored Science panel, `aria-current="page"` link, visible Ferry Beach location, and retained `location`/`event` query parameters. It then opens the ledger and asserts the retained event row is selected. The existing same-document Back/Forward scenario remains in its original page and continues to run at both widths.

Corrective commands and results:

```text
python3 scripts/qualify_campaign8_release.py /tmp/eng009-nav-candidate
candidate_id=sacocast-campaign8-08408919714e
datasets=99
status=qualified

node --check platform/app.mjs
python3 -m py_compile tests/campaign8_navigation_smoke.py
git diff --check

env -u SACOCAST_LIVE_SMOKE PLAYWRIGHT_BROWSERS_PATH=/tmp/eng009-playwright \
  /tmp/eng009-browser-venv/bin/python tests/campaign8_navigation_smoke.py \
  --base-url http://127.0.0.1:8766/
PASS: Campaign VIII canonical navigation, bookmarks, history, context, keyboard and focus at 390/1440

env -u SACOCAST_LIVE_SMOKE PLAYWRIGHT_BROWSERS_PATH=/tmp/eng009-playwright \
  /tmp/eng009-browser-venv/bin/python tests/campaign8_a11y_tables.py \
  --base-url http://127.0.0.1:8766/
PASS: overflow focus/arrow behavior, fit-table tab exclusion, resize/rerender, and failing catalog control

env -u SACOCAST_LIVE_SMOKE PLAYWRIGHT_BROWSERS_PATH=/tmp/eng009-playwright \
  /tmp/eng009-browser-venv/bin/python tests/campaign8_final_readiness_smoke.py \
  --base-url http://127.0.0.1:8766/
PASS: final readiness science interaction and responsive widths 320/375/390/430/768/1440
```

Pinned runtime remained Playwright `1.60.0`, Chromium revision `1223`, Chrome for Testing `148.0.7778.96`; `SACOCAST_LIVE_SMOKE` was unset. The first attempted corrective test invocation exposed only a Playwright test-harness API incompatibility (`BrowserContext.new_page()` cannot take viewport arguments); the test was corrected to use a new browser context, with no product change or scope expansion.

## Boundaries and unverified gates

This is a tested nonproduction checkpoint only. No Safari, physical device, owner HTTPS preview, legacy root/EastCast route rewrite, production endpoint, Worker/D1 state, release, deployment, notification, credentials, or optional live smoke was used or claimed. The prescribed legacy remote-tile limitation and unrelated release gates remain unchanged.
