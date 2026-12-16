# ENG-009-A11Y-01 evidence R1

Status: evidence delivered; formal ENG-009-A11Y-01 closure, owner review, physical-device review and release authorization remain separate.

## Scope and source

- Assignment: `ENG-009-A11Y-01-EVIDENCE-R1` at `58d77174ce605b430b4836179199c6d28572ec0a`.
- Approved scope review: `ef8a64118d1e36ad5edc421bd00cbd2437904e39`.
- Exact starting implementation: `4997cb359da61ccdddafa3e7947817162331051a` on `implementation/coastal-platform-campaign-8`.
- Historic comparison: `42d01e75e11d04f72b26e717f4ab5d0579902843`, used read-only from an isolated worktree and artifact.
- Evidence-harness commit: `9cbf54a642bef0d70381373a70db846b99323224`.
- Product source, styles, artifacts, workflows, production services, notifications and data contracts were not changed.

The pre-edit remote branch readback was exactly `4997cb359da61ccdddafa3e7947817162331051a`; the open-PR query returned no results. The same branch/writer check was repeated after validation and before publication; the remote remained at that SHA and the open-PR query remained empty.

## Runtime and assembled candidate

The actual user-facing entry point was the assembled offline candidate served at `http://127.0.0.1:8768/`, exercising `?view=atlas` and `?view=ledger`.

- Candidate: `sacocast-campaign8-9cbf54a642be`.
- Candidate source: `9cbf54a642bef0d70381373a70db846b99323224`, branch metadata `implementation/coastal-platform-campaign-8`.
- Qualification: `scripts/qualify_campaign8_release.py` returned `status=qualified`, 99 datasets, 8 locations.
- Publication id: `f6b7006ddcd5c1c8`.
- Candidate `data/publication-manifest.json` SHA-256: `2ff98ecc27f81fc1c9121b5f361c8bc52a31db69bb2157e01d52fea879baecaf`.
- Candidate `app.mjs` SHA-256: `9c7a1f8e884ce13843d05479dbe4b9747fbcd5266fa8dc7961907a9e54555976`.
- Candidate `styles.css` SHA-256: `ebffb0d20f92c0d10597984db2975c1f3baafc87bdf63ff2c3ebda638a10ca98`.
- Python `3.12` workspace venv; Playwright `1.60.0`; Chromium revision `1223`, Chrome for Testing `148.0.7778.96`.
- Chromium executable SHA-256: `adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f`.
- `SACOCAST_LIVE_SMOKE` was unset/disabled. No live smoke, preview, production endpoint, private Actions, spend or real notification was used.

## Evidence exercised

The strengthened `tests/campaign8_a11y_tables.py` passed at 320, 390, 768 and 1440 CSS px. At each overflowing width it performed actual keyboard traversal around the wrapper in both directions:

- `Tab` from the preceding focusable control entered the exact `.data-table` wrapper, then `Tab` exited to the following control.
- `Shift+Tab` from the following control entered the exact wrapper, then `Shift+Tab` exited to the preceding control.
- At 320px it also exercised real `ArrowRight`, `ArrowLeft`, `End` and `Home` behavior and verified scroll movement and return to zero.
- At 1440px, fitting tables had no role, name, hint, or `tabindex`; a real Tab sweep across the page contained no `.data-table` focus stop.
- The Island View Street table retained its caption, 2 body rows, 2 row headers, EPSG:26919, NAVD88, units and producer-provenance wording. The ledger rerender retained the selected event and passed the same bidirectional traversal check.
- Resize/rerender behavior was checked across all four widths. A fresh context with the historical catalog forced to HTTP 503 rendered `Historical catalog unavailable.` and no table.

### Same-browser comparison

The baseline and current artifacts used the same pinned browser and the same viewport sizes. The table geometry/content is comparable; the A11Y fields are intentionally a behavioral comparison because the historic product had no enhancement:

| CSS width | Historic client/scroll | Current client/scroll | Historic wrapper | Current wrapper |
| --- | ---: | ---: | --- | --- |
| 320 | 263 / 928 | 263 / 928 | no role, no tabindex, no hint | `role=region`, `tabindex=0`, visible hint |
| 390 | 333 / 928 | 333 / 928 | no role, no tabindex, no hint | `role=region`, `tabindex=0`, visible hint |
| 768 | 687 / 928 | 687 / 928 | no role, no tabindex, no hint | `role=region`, `tabindex=0`, visible hint |
| 1440 | 1327 / 1327 | 1327 / 1327 | no role, no tabindex, no hint | no role, no tabindex, no hint |

Thus no fabricated before/after numeric delta is claimed for keyboard semantics. The current result proves the scoped addition, while the 1440 result proves that fitting tables retain the historic no-stop behavior.

## Commands and results

```text
python3 scripts/build_campaign8_candidate.py --offline --output /workspace/eng009-candidate \
  --commit 9cbf54a642bef0d70381373a70db846b99323224 \
  --branch implementation/coastal-platform-campaign-8
candidate_id=sacocast-campaign8-9cbf54a642be datasets=99

python3 scripts/qualify_campaign8_release.py /workspace/eng009-candidate
status=qualified

env -u SACOCAST_LIVE_SMOKE SACOCAST_BROWSER_EXECUTABLE=<pinned Chromium> \
  python tests/campaign8_a11y_tables.py --base-url http://127.0.0.1:8768/
PASS: overflow focus/arrow behavior, bidirectional Tab traversal, fit-table tab exclusion, resize/rerender, and failing catalog control

python tests/campaign8_navigation_smoke.py --base-url http://127.0.0.1:8768/
PASS: ... navigation, bookmarks, history, context, keyboard and focus at 390/1440

python tests/campaign8_final_readiness_smoke.py --base-url http://127.0.0.1:8768/
PASS: ... science interaction and responsive widths 320/375/390/430/768/1440

SACOCAST_LIVE_SMOKE=0 bash scripts/validate-local.sh
410 Python tests passed; 283 Node/Worker tests passed; artifact assembly and verification passed;
map fallback passed; the prescribed unchanged external map stage stopped with 18 requested,
0 loaded, blankFraction=0.9871 (Insufficient fetched map tiles). Later validator stages are not claimed.
```

## Screenshot receipts

All four are sanitized local renders of the public research fixture, captured with the same pinned browser and viewport pair:

- [current 320px](a11y-01-r1/atlas-320.png) — SHA-256 `09ab82f72ab47a8e26cade52cf5621fd2fac1ebf580deabc1cc32896205d7b55`.
- [current 1440px](a11y-01-r1/atlas-1440.png) — SHA-256 `890032611940c1db85102d1b0416e7e63f4592e500aef97514a9111c96a65672`.
- [historic 320px](a11y-01-r1/baseline-atlas-320.png) — SHA-256 `d7ed46d68f9e0fa55863a3eb35bb86f41a455245d0fb948334264a6f8ea116ff`.
- [historic 1440px](a11y-01-r1/baseline-atlas-1440.png) — SHA-256 `47cb1e47a87388333ae640ab498769d4819b25b4bedb5cfd44787ca2b1157014`.

## Boundaries

This closes the requested local evidence gap only. It does not establish Safari, physical iPhone, touch, VoiceOver, hosted HTTPS preview, deployment, production acceptance, release authorization or formal independent review. The unchanged external map gate remains stopped and is not represented as green. No actual product defect was found; no app-code expansion was needed.
