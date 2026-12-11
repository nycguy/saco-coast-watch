# Campaign II owner report

## Executive summary

Campaign II recovered the cumulative implementation from `88a41706920bab39c8def122da8410c8434c2045`, recovered the research branch at `05e191d6`, created and pushed `implementation/sacocast-12h-campaign-2`, and matured the application through forecast archival, historical evidence, populated GIS context, native wave interpretation, beach geometry context, compound-context quality gating, and independent review. No production state, Worker, D1, schedule, subscriber record, notification, or protected acceptance cohort was changed.

Recorded campaign timestamps run from `2026-12-11T12:08:46Z` through the current checkpoint at approximately `2026-12-11T13:50:00Z` (about 1 hour 41 minutes elapsed). Reliable cumulative active-execution seconds are not exposed by the platform; active duration is therefore not fabricated.

## WHAT USERS WILL NOTICE IN THE NEXT RELEASE

- A populated historical shoreline context layer for four MGS survey segments, with a toggle, survey metadata, source link, CRS and explicit historical-only wording.
- Searchable seven-event coastal storm dossiers with real Portland CO-OPS evidence for January 2018 and January 2024 plus source links.
- Optional NWS coastal-grid wave guidance uses native intervals, endpoint-change wording, sample sufficiency and stale-data withholding.
- Beach comparison profiles can show matched MGS geometry-only endpoint bearings for Old Orchard and Pine Point; unsupported locations explicitly remain qualitative.

These changes are on the cumulative Campaign II branch only. They are not deployed.

## WHAT IS ACTUALLY OPERATIONAL

- Existing production data-delivery, immutable publication, SHA-256, atomic activation and last-known-good architecture remains preserved.
- Development implementation: bounded archive/store/retrieval, one real NWS capture, historical dossier rendering, MGS GeoJSON map loading, native wave parsing, geometry derivation, and one-to-one compound-context matching.
- Deterministic tests, assembled artifact checks, and Chromium browser smoke passed at 320, 375, 390, 430, 768 and 1440 pixels.

## WHAT REMAINS FOUNDATIONAL OR EXPERIMENTAL

- Forecast archive cadence is not continuous and is not activated in production.
- Forecast verification has no sufficient real issued-forecast/observation cohort.
- Wave endpoint change is not a fitted trend; directional, swell-partition, runup, setup and energy-period claims remain unsupported.
- MGS geometry is a compact 2006–2017 surveyed subset, with vegetation shore type retained; it is not current shoreline, inundation or exposure modeling.
- Compound analysis is an exploratory quality gate only; it is not a hydrodynamic or flood-depth model.

## WHAT STILL REQUIRES ADDITIONAL SCIENTIFIC VALIDATION

Explicit forecast revision history, station/source identity matching, uncertainty reporting, independent historical raw-response retention, a real forecast/observation cohort, beach-specific wave transformation, shoreline curvature/orientation validation, river travel-time and tidal-lag analysis, and any quantitative compound-flood relationship. Native forecast intervals are now preserved and used for in-interval matching.

## MATURITY MATRIX

See the authoritative [MATURITY-REGISTER.csv](MATURITY-REGISTER.csv). Current counts are M0 0, M1 0, M2 1, M3 0, M4 5, M5 5, M6 3, M7 0, M8 0. M8 is not claimed.

## AUTHORITATIVE DATA ACQUIRED

- NOAA CO-OPS Portland station 8418150 water-level captures for January 2018, January 10 2024 and January 13 2024, with source hashes and provenance.
- A real NWS GYX/70,49 capture with 13 normalized points, retained as late/ineligible rather than presented as an operational archive; pre-issuance points are now always excluded from eligibility.
- Maine Geological Survey Beach Mapping ArcGIS response, reduced to four bounded EPSG:4326 segments with source hash, survey year and shore type.

## HISTORICAL, GIS AND VERIFICATION COVERAGE

Seven source-backed event dossiers are searchable. Portland gauge evidence is not beach depth; local wave, wind, pressure, discharge and impact time series remain incomplete. The verification pipeline is ready and weak-sample gated, but accuracy is withheld.

## DURABLE EVIDENCE AND SCREENSHOTS

- [Evidence register](EVIDENCE-REGISTER.csv)
- [Current-head validation](evidence/full-validation-2026-12-11.md)
- [Independent challenge review](evidence/independent-challenge-review.md)
- [WP04 GIS evidence](evidence/wp04-gis-layer.md)
- [WP05 wave evidence](evidence/wp05-wave-trend.md)
- [WP06 beach geometry evidence](evidence/wp06-beach-geometry.md)
- [WP03 historical evidence](evidence/wp03-history-expansion.md)
- [Mobile screenshot](evidence/coastal-intelligence-390.png) · [desktop screenshot](evidence/coastal-intelligence-1440.png)

## TEST RESULTS

Current-head deterministic validation passed 264 Python tests, 33 Node test files, syntax checks and assembled-artifact checks. The final scientific integrity fix also has a passing circular-direction regression. The sandbox again blocked the local HTTP listener, so the current head did not rerun browser smoke; the preceding interval-checkpoint evidence passed map/tide/briefing/coastal-intelligence/EastCast/alerts/push/location browser smoke at six responsive widths. This is Chromium-managed validation, not physical iPhone Safari or VoiceOver verification.

## RESOURCE SUSTAINABILITY

The $0 recurring-cost target is preserved. Archive byte/run/retention caps, bounded source requests, optional-source isolation, mobile payload guards, and 4 MiB/12 MiB publication response caps remain. Open risks are client request fan-out/backoff and Git history growth from rolling imagery; these block a stronger release qualification claim.

## WHAT PREVENTS PRODUCTION RELEASE

The protected 72-hour operational acceptance cohort remains active until earliest completion `2026-12-13T02:00:52Z`. Separate owner authorization is required. Additional blockers are incomplete continuous archival, absent forecast verification sample, unresolved production artifact/request-budget hardening, open scientific validation, and no physical-device accessibility verification.

## COMMITS AND LINKS

- Campaign branch: [implementation/sacocast-12h-campaign-2](https://github.com/nycguy/saco-coast-watch/tree/implementation/sacocast-12h-campaign-2)
- Latest implementation checkpoint: `3498377f`
- Prior durable campaign checkpoint: `d9de428a`
- [Campaign state](https://github.com/nycguy/saco-coast-watch/blob/implementation/sacocast-12h-campaign-2/docs/campaign-12h-2/CAMPAIGN-STATE.json)
- [Resume instructions](https://github.com/nycguy/saco-coast-watch/blob/implementation/sacocast-12h-campaign-2/docs/campaign-12h-2/RESUME.md)
- [Release readiness](https://github.com/nycguy/saco-coast-watch/blob/implementation/sacocast-12h-campaign-2/docs/campaign-12h-2/RELEASE-READINESS.md)

## EXACT DEPLOYMENT PROCEDURE

Do not deploy during the protected cohort. After owner authorization and successful acceptance: reconcile the branch with current `main`, run `bash scripts/validate-local.sh`, build and verify the assembled Pages artifact, use the existing guarded Pages workflow, verify immutable publication and SHA-256 coherence, then perform independent live read-only verification. Worker/D1 changes use their separate guarded workflow.

## EXACT ROLLBACK PROCEDURE

Stop the new release workflow, restore the last-known-good immutable application/data publication using repository discovery and SHA-256 verification, confirm whole-publication coherence, and independently verify the live URL. Never mix datasets from different publications. Do not reset or shorten the protected cohort.

## EXACT CONTINUATION INSTRUCTIONS

Read [RESUME.md](RESUME.md) and [CAMPAIGN-STATE.json](CAMPAIGN-STATE.json), verify the branch and clean working tree, and preserve the current development-only state. After `2026-12-13T02:00:52Z`, and only with owner authorization, reconcile with current `main`, perform live read-only validation, and follow the existing guarded publication or rollback procedure. Do not repeat WP00–WP07 or alter production before that gate.

## CONTINUATION CHECKPOINT — GOVERNANCE AND PRODUCT SEPARATION

At `f850243f`, permanent governance was added to `AGENTS.md` and `docs/engineering/`, including instruction precedence, scientific standards, workflow/release rules, environment limitations, security, resource budgets, and recovery protocol. ADR-001 compares five separation strategies and selects a reversible one-repository foundation with separate product configuration and artifacts. `data/products/v1.json` registers SacoCast and the internal working designation Coastal Intelligence Platform; the second product is explicitly development-only with no production target. Validator and policy tests prevent duplicate IDs, reserved names, unprotected production resources, and accidental production targeting.

The full prescribed local validation then passed with 268 Python tests, 256 Node tests, syntax checks, assembled-artifact checks, and pinned Playwright Chromium browser suites at 320, 375, 390, 430, 768, and 1440 pixels. This does not claim physical iPhone/VoiceOver, hosted external HTTPS, or production qualification. The implementation checkpoint was pushed to `implementation/sacocast-12h-campaign-2`; the separate state/evidence checkpoint follows.

The branch also contains `forecast-archive-validation.yml`, a narrow PR/manual validation-only path with read-only contents permission, one bounded NWS capture, one-day artifact retention, and no Pages/Worker/D1/data-publication/notification access. Its local YAML and policy contract checks pass; it has not been dispatched, so no hosted run is claimed.

## WHY THE CAMPAIGN HAS NOT CONCLUDED

The platform has not exposed a reliable active-execution counter, and meaningful authorized work remains: release hardening, scientific validation, and durable accounting. The campaign is therefore not declared complete merely because primary work packages were visited. It remains resumable at WP10.
