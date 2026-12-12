# QA 001 release qualification framework

QA-001 is an independent, executable release-quality gate for the next-generation coastal intelligence application. It runs against an assembled artifact and does not import application modules, change feature code, deploy, write production data, send notifications or add recurring services. The current result is release blocked; it is not a release authorization.

## Baseline and reviewed inputs

The qualification branch is `research/coastal-platform-release-qualification` with harness commit `885340b1a93e35599d052283d6334b180b29f1e7` and final remote checkpoint `9d545e8eb5fb57aff2939f3bd84a333a4ddaaabf`. The session refreshed the coordination register on `ops/project-coordination`, read the QA-001 and ENG-006 assignments, and reviewed these actual branch heads:

| Input | Branch | Observed head | Qualification conclusion |
| --- | --- | --- | --- |
| ENG-005 | `implementation/coastal-platform-campaign-4` | `40dde58646bcc3aadbbc8ba2d283206133e24004` | Historical products are bounded and reproducible in the reported scope; Camp Ellis datum mapping, NDBC missing months and UNE reuse remain gated. |
| UX-004 | `implementation/coastal-platform-hybrid-ux` | `fb475785346726e8f9670aa8dcb3d5f0ed62c630` | Hybrid shell and semantic contracts are useful integration inputs; physical iPhone/VoiceOver and participant comprehension remain open. |
| LIVE-001 | `research/coastal-operational-sources` | `1b0647a56e20bff3ce4401f27e23333ed1209efe` | ERDDAP/source adapters have evidence and explicit 404/rights limitations; managed browser gate was not passed on that branch. |
| GIS-005 | `research/coastal-gis-integration` | `b86a0fd89142a7ca03838d08fc97792d49741586` | Static artifacts are bounded and source-labelled; original terrain materialization, common datum, continuous bathymetry and dynamic validation remain gated. |
| ENG-006 | `implementation/coastal-platform-campaign-5` | `1b4867e3d09e0e11bdef96b25f9587819ebea2ce` | Ready, not dispatched; QA-001 results are integration input, not permission to merge or deploy. |

## Executable infrastructure

The reusable harness is in `qa/`:

- `release_qualification.py` scans assembled assets, manifests, JSON integrity, location joins, scientific contracts, PWA identity, offline behavior, accessibility metadata, workflow pinning, privacy and byte budgets.
- `failure_model.py` injects missing, malformed, corrupt and oversized publication inputs and verifies all-or-nothing activation with last-known-good recovery.
- `test_release_qualification.py` tests the detectors with valid and defective synthetic fixtures.
- `run_release_qualification.py` writes a machine-readable evidence record and exits `2` when P0/P1 findings block release.

Run the independent checks with:

```bash
python3 -m unittest discover -s qa -v
python3 scripts/build_validation_artifact.py /tmp/sacocast-qa-artifact
python3 qa/run_release_qualification.py \
  --artifact /tmp/sacocast-qa-artifact \
  --evidence docs/qa-001/evidence/release-qualification.json
```

Run the existing deterministic suites separately so QA evidence can distinguish inherited application coverage from independent release probes:

```bash
python3 -m unittest discover -s tests -q
node --test tests/*.mjs alerts/test/*.test.mjs
bash scripts/validate-local.sh
```

The final command is intentionally allowed to stop at the first browser gate. For a complete browser sweep, start the local artifact server and run each smoke script independently; no script in this QA campaign sends a notification or writes a production service.

## Gate matrix

| Gate | Executable evidence | Release rule | Current result |
| --- | --- | --- | --- |
| Scientific accuracy | Existing scientific unit suites plus QA threshold/datum probes and historical benchmark review | Portland 8418150 thresholds remain 12/13/14 ft MLLW; no unsupported conversion, interpolation or exposure claim | Deterministic contracts pass; broader datum/calibration gates remain open. |
| Data integrity | Publication manifest byte/hash check, malformed JSON injection, whole-bundle activation model | No partial or mixed publication may activate | Passed in QA model and existing publication tests. |
| Vertical datum | Station/datum identity assertions, native wave/runup field checks, ENG-005/GIS-005 evidence review | Cross-datum arithmetic is blocked until direct evidence exists | Release gate remains open; Camp Ellis/terrain conversion is unresolved. |
| Historical reproducibility | Hash/manifest review, fixed-window and benchmark tests, archive limitations | Same inputs and revision reproduce the same counts, hashes and gaps | Existing bounded products pass; restricted UNE reuse and missing months remain explicit. |
| Operational reliability | Source status, stale/future/malformed/unavailable fixture coverage; live-source reports | A source outage is visible and cannot become zero/all-clear | Deterministic tests pass; LIVE-001 404 and freshness limitations remain. |
| Geographic validation | Asset reachability, registry join, CRS/geometry/source-role review | No unqualified precise geometry, flood extent, road safety or dynamic claim | Blocked by ID join mismatch; GIS dynamic gate remains closed. |
| Unit/regression/integration | Python 315 passed, Node 261 passed, QA 4 passed, artifact verifier passed | All deterministic suites pass with no weakened tests | Passed. |
| Deployment artifact | HTML references, manifest icons, JSON schemas, hashes and byte budgets | Every release asset is present, parseable and bounded | Passed for assembled artifact. |
| PWA identity/cache isolation | Manifest names, worker namespaces, storage/product identities | SacoCast, platform and EastCast cannot cross identity or notification state | Identity probe passes; main worker has no offline fetch/cache path. |
| Mobile/desktop browser | Managed Chromium viewport sweeps at 320/375/390/430/768/1440 via existing smokes | All required widths, keyboard, focus, zoom and reduced-motion checks pass | Responsive/accessibility, weather alerts, tide/briefing, Camp Ellis, coastal intelligence, push UI and location/marine pass. |
| Accessibility/usability | Existing keyboard, focus, text enlargement, reduced-motion, semantic chart/table and static metadata checks | No critical/serious automated violations; physical VoiceOver/device gate separately accepted | Local browser coverage passes; physical iPhone Safari/VoiceOver and comprehension are open. |
| Performance/resource use | Per-dataset and aggregate byte caps, mobile budgets and browser layout checks | 4 MiB dataset cap, 12 MiB publication cap, mobile budgets and bounded fetches | Budgets pass for assembled validation artifact. |
| Security/privacy | External executable scan, workflow pin scan, origin/credential URL scan, notification mock-only policy | No private IDs/URLs, floating actions or unintended external code | Blocked by unpinned workflow actions and EastCast unpinned external Leaflet. |
| Offline/failure recovery | Synthetic missing/stale/malformed/corrupt/oversized model and existing last-known-good tests | Whole verified last-known-good remains active; shell/data recovery is explicit | LKG model passes; main PWA offline shell/cache gate fails. |
| Cost | Free-tier register, local fixtures, no production writes or paid services | $0 recurring; no paid APIs/runners; hard caps enforced | No recurring cost added; release still blocked by quality findings. |

## Actual results on 2026-12-12

- QA unit suite: 4 passed.
- Existing Python suite: 315 passed.
- Existing Node and Worker suite: 261 passed.
- Artifact assembly and `verify_site_artifact.py`: passed.
- Full prescribed validation: stopped at map smoke after the managed Chromium launch succeeded. The map loaded `0/18` tiles and reported `blankFraction=0.9871`.
- Independent remaining browser sweep: tide/briefing, responsive/accessibility, weather alerts, Camp Ellis, coastal intelligence, push UI and location/marine passed. EastCast failed because `#eastMap .leaflet-pane` did not initialize within 20 seconds.
- Static QA scan: 19 P1 findings. They cluster into the location join defect, missing main-PWA offline fetch/cache, one external Leaflet script, and floating-version GitHub Actions dependencies.
- Tooling limitation: the repository pins Playwright 1.60.0, while the managed runtime used for this execution reports Playwright 1.62.0 and browser v1234. The browser path was installed in workspace-local storage and was not replaced with system Chromium.

## Prioritized defect register

### P1 QA-GEO-002: location registry join mismatch

`data/coastal-intelligence.json` uses profile IDs such as `camp_ellis` and `old_orchard_beach`, while `data/locations/v1.json` uses IDs such as `camp-ellis`, `oob-central` and `oob-ocean-park`. The two datasets cannot be joined by ID, so a selected location can silently lose its source-aware profile or show inconsistent metadata. This is the known ENG-006 schema defect and must be corrected with a single versioned mapping plus a regression fixture.

### P1 QA-OFFLINE-001: installable main PWA has no offline fetch/cache path

`push-sw.js` handles push and notification clicks only. It does not intercept fetches or cache the shell. The publication module can retain a verified last-known-good data bundle after the application has loaded, but that is not equivalent to an offline-installable shell and does not guarantee reload recovery. ENG-006 must either add bounded versioned shell/data caching with eviction and corruption tests or remove the offline PWA claim.

### P1 QA-SEC-001: EastCast loads executable Leaflet from unpkg

`eastcast/index.html` references `https://unpkg.com/leaflet@1.9.4/dist/leaflet.js`. This bypasses the repository’s local vendor boundary and the EastCast map smoke timed out before Leaflet initialized. Vendor the already-qualified Leaflet asset or make the dependency and integrity policy explicit, then rerun with an offline fixture.

### P1 QA-CI-001: floating GitHub Actions versions

The current workflow set uses version tags such as `actions/checkout@v7.0.1`, `actions/setup-node@v7.1.0`, `actions/upload-artifact@v7.0.2`, `actions/configure-pages@v6.0.0`, `actions/upload-pages-artifact@v5.0.0`, `actions/deploy-pages@v5.0.1` and `actions/setup-python@v6.0.0`. QA records each occurrence in the machine-readable evidence. Pin them to immutable SHAs or document an approved, tested exception.

### P1 QA-BROWSER-001: external map tiles are unavailable in the managed browser

The map smoke is technically reproducible but the browser receives no tile responses, leaving 98.71% of sampled pixels blank. This may be an environment/network policy limitation rather than a product defect; it is still a release gate until an offline/vector fallback is asserted independently and the external-tile failure is visibly degraded in the UI.

## Failure and degradation matrix

The harness uses deterministic fixtures for:

| Injected condition | Required behavior |
| --- | --- |
| Missing dataset | Candidate publication is rejected; prior whole bundle remains active. |
| Malformed JSON | Candidate publication is rejected; parse error is visible. |
| Hash/byte mismatch | No partial activation; integrity failure is retained in evidence. |
| Stale/future timestamp | Source is unavailable/stale, never zero or all-clear. |
| Empty requested source | `missing` or `unavailable` is preserved, not treated as a successful empty observation. |
| Upstream HTTP/HTML error | Source failure is isolated from other sources; no fabricated value. |
| Storage quota/unavailable | In-memory verified bundle remains usable; storage failure does not clear it. |
| Offline reload | Shell and last-known-good data must recover under the final service-worker contract. Current main-PWA shell gate is not met. |

## ENG-006 integration instructions

1. Copy or merge only `qa/` and the QA-001 docs/evidence; do not copy product code or production workflow changes from this branch.
2. Keep the QA runner pointed at the assembled candidate artifact, not the source tree. Run the build step before scanning so every reference and hash is checked as shipped.
3. Resolve QA-GEO-002 by defining the authoritative location ID mapping and add a fixture that rejects unmapped profiles and registry entries.
4. Resolve QA-OFFLINE-001 with a bounded cache namespace per product, versioned shell assets, immutable data validation, quota handling, offline reload, corrupt-cache rejection and recovery tests.
5. Vendor or explicitly qualify EastCast’s Leaflet dependency and add an offline map fixture; do not treat tile success as proof of geographic/scientific validity.
6. Pin workflow actions, rerun the security scan and keep the zero-cost hard limits.
7. Rerun Python, Node, QA, artifact, browser, accessibility, performance and failure-injection gates. Attach the new JSON evidence and review all P0/P1 findings before any release decision.

## Acceptance and release gates

The QA-001 acceptance condition is an executable harness plus evidence, not a green release claim. ENG-006 may request a release review only when:

- all P0/P1 findings are cleared or owner-approved with a documented compensating control;
- the candidate artifact has complete references, matching hashes and bounded payloads;
- scientific station, unit and datum contracts are preserved with reproducible benchmarks;
- missing, stale, malformed, unavailable, offline and recovery cases are visible and tested;
- all required mobile/desktop and accessibility gates pass, with physical iPhone Safari/VoiceOver separately accepted;
- no private source identifier, unauthorized data, recurring cost, production write or deployment is introduced;
- the final 72-hour operational acceptance remains separately complete before claiming production reliability.

## Rollback and limitations

QA-001 changes are isolated to this branch. To roll back the QA contribution, revert the harness/documentation commits on the integration branch; no Worker, D1, Pages, schedule, subscriber or notification state needs rollback. ENG-006 must not interpret QA evidence as merge or deployment authorization. Physical iPhone Safari safe-area behavior, VoiceOver, participant comprehension, external tile availability under the final hosting policy, common Camp Ellis/terrain datum, continuous bathymetry, dynamic calibration, 72-hour operational acceptance and unresolved data rights remain outside this checkpoint.

