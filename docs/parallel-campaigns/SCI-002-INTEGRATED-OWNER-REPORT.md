# SCI-002 integrated coastal science campaign owner report

Date: 2026-12-12 UTC  
Repository: `nycguy/saco-coast-watch`  
Branch: `research/coastal-science-campaign-2`  
Scope: scientific reconciliation, source qualification, evidence handoff and research architecture. No production, `main`, Worker, D1, schedule, subscriber, notification or acceptance-cohort change was made.

## Executive result

SCI-002 reconciled the registered scientific workstreams against their actual remote branch heads, published reports and the private `SacoCast Research Data` inventory. The campaign confirms that DATA-003 is complete for its registered recovery scope and that NOTIFY-001 is complete as architecture research. The remaining science assignments are genuine partial checkpoints, not completed operational products.

The campaign did not repeat the independently verified DATA-003 historical archive recovery, INFRA-003/004 terrain transfer, GIS-004 archive transfer or SCI-001 BAG acquisition. It instead created a durable cross-assignment inventory and release-gate record that ENG-007 can consume without treating research packages as operational data.

The most important scientific conclusion is unchanged but now reconciled across branches: SacoCast has qualified station observations, chart-derived water geometry, bounded bathymetric survey evidence, descriptive historical impacts, analytical wave benchmarks and public infrastructure inventories. It does not yet have a continuous local bathymetric surface, a survey-backed Camp Ellis sensor-zero tie, georeferenced independent flood-extent observations, a calibrated dynamic hindcast, an independently validated wave/runup/overtopping product or forecast-skill evidence.

## Reconciled current state

Actual branch heads were independently refreshed from the remote repository on 2026-12-12. The register had lagged some coordination activity, especially the coordination branch itself. The exact heads and evidence paths are machine-readable in `SCI-002-ASSIGNMENT-STATUS.json`.

### Complete within registered scope

- DATA-003 durable recovery and reproduction: 12 archives, 169,530,694 bytes, 17 private chunks, independent retrieval and checksum verification, ZIP/TAR integrity and byte-for-byte historical catalog reproduction. UNE reuse remains restricted.
- INFRA-003 and INFRA-004 bounded private terrain transfer: original terrain archive preserved, chunks independently retrieved, reassembled and structurally inspected. This is a transfer qualification, not a calibrated terrain or flood model.
- NOTIFY-001 architecture research: online-first PWA, iPhone Home Screen, standalone launch, Web Push, service-worker receipt, existing Worker/D1 reuse and zero-recurring-cost constraints are documented. Physical iPhone acceptance and later implementation gates remain open.
- UX-001 research and UX-003 owner direction: the approved hybrid Signal Board, Coastal Atlas and Evidence Ledger direction is preserved.

### Partial or reuse-gated checkpoints

GIS-003/004, SCI-001, IMPACT-001/002, WAVE-001, EXPOSURE-001, LIVE-001, FCST-001/002 and UNE-001 all contain actual evidence and usable handoff material, but each retains at least one release gate. The exact state is not inferred from session titles. It is taken from the latest remote report and branch head recorded in the status matrix.

### Operationally blocked products

No dynamic coastal flood model, local wave or splashover forecast, property-level flood prediction, road-closure prediction, Camp Ellis Portland-MLLW threshold, public restricted UNE dataset or forecast-accuracy claim is release eligible. The blockers are scientific or permission gates, not a lack of software execution.

## Actual evidence inventory

### Historical observations and forecasts

DATA-003 preserved raw and derived products privately and reproduced the registered event analysis. The archive includes NOAA Portland observations and astronomical predictions, USGS Camp Ellis parameter 00065 records, NDBC 44007 cmanwx files, selected UNE packages and analysis outputs. Portland thresholds remain station-scoped at 12.0, 13.0 and 14.0 ft MLLW. Camp Ellis remains native USGS gage height in feet above NAVD88, radar, with no conversion to Portland MLLW.

FCST-001 and FCST-002 captured actual current NWS products and observations, but the eligible-pair count remains zero. A retrospective or revised model output is not treated as an archived as-issued forecast. No forecast-skill statistic is claimed.

### Bathymetry and vertical reference

GIS-004 qualified 155 USGS 3DHP waterbody polygons, 425 clipped flowlines, 287 NOAA ENC depth areas, 311 depth contours and 1,498 soundings. These are actual source geometries and chart evidence, not a continuous seabed raster.

SCI-001 acquired NOAA NCEI W00449 and H12726 BAG products. W00449 is a 1 m Saco River survey from 2016-05-19 through 2016-05-26 using MLLW depth and NAD83 / UTM 19N. H12726 contributes 4 m combined BAG coverage from 2015-01-06 through 2015-02-05. The reported valid-cell union covers approximately 21.927% of the computational domain, and the local primary AOI remains largely uncovered. Survey-specific uncertainty bands are retained; they are not combined into a false mosaic error budget.

### New MGS nearshore source qualification

SCI-002 found and queried the public Maine Geological Survey Nearshore Survey System ArcGIS FeatureServer. The service returned 1,065,976 point features in EPSG:26919 with an `Elev_m_NAVD` field. Filtered service counts returned 59,319 Camp Ellis points and 320,186 Saco points. The Camp Ellis records span 2016-09-02 through 2025-10-11 in the service, while the Saco records span 2018-08-27 through 2022-08-19. Representative geometries, attributes, query URLs and response hashes are preserved in `SCI-002-MGS-NSS-QUALIFICATION.json`.

The MGS FAQ describes the processed soundings as NAVD88 in a Geoid18B context and describes 10 m natural-neighbor rasters only where point density supports raster creation. This is a material new nearshore evidence source, especially for Camp Ellis and Saco survey-era comparison. It is not treated as a continuous land-to-seabed surface, a complete uncertainty model, a direct Camp Ellis gauge tie or an operational model input without AOI intersection, layer metadata review and independent QC.

The Camp Ellis historical report evidence identifies the station context as NAVD88 with a zero-foot conversion to NAVD88. Current USGS metadata identifies parameter 00065 as feet above NAVD88, radar. Neither item proves a current surveyed sensor-zero tie or a defensible conversion to Portland MLLW. NOAA VDatum samples provide modelled crosswalk evidence with reported uncertainty, not a gauge calibration.

### Historical impact and validation evidence

IMPACT-001 produced 12 source-linked records, four event dossiers and eight calibration or validation candidates covering December 23, 2022 and January 10 and 13, 2024. The evidence is deliberately descriptive where source geometry is absent. IMPACT-002 adds station-event peaks for January 4 and March 2, 2018 in NAVD88 and preserves a calibration versus held-out validation concept. USGS ScienceBase/STN high-water-mark files were not qualified because the available endpoints returned HTTP 403. No inundation polygon was inferred from a photograph, narrative or isolated station value.

### Wave and infrastructure evidence

WAVE-001 qualified actual NERACOOS B01, two UNE Spotters and NDBC 44007 records and executed dependency-free numerical benchmarks for linear dispersion, group velocity, shoaling/refraction bookkeeping, breaking limits and synthetic Stockdon-style runup. The NOAA/NWS nomogram method was recovered, but coefficients and calibration rows were not available in executable form. No local operational wave, runup, overtopping or splashover product is claimed.

EXPOSURE-001 qualified 189 MaineDOT public asset records, 4,343 road-context records and 328 exact source-record relationships, including 73 bridges, 22 large culverts and 94 cross-culverts. The inventory does not establish condition, damage, closure, ownership, flood exposure or public safety. Protective-feature geometry and crest elevations remain missing.

## Private archive reconciliation

The existing owner-only Drive folder contains the registered source and handoff structure, including `06_BATHYMETRY`, `10_HISTORICAL_EVIDENCE`, `12_HANDOFF_PACKAGES` and `00_REGISTRY`. The following private manifests were inspected or verified by metadata and content:

- `DATA-003-DRIVE-MANIFEST.json` and the public hash-only `DATA-003-PUBLIC-MANIFEST.json`.
- `SCI-001-DRIVE-MANIFEST.json`: 120,053,760-byte archive, six chunks at or below 20 MiB, reassembly SHA-256 `1e71c6bb2616ee2f79353fba3688aaab352109aa11297b6d923329f8cccd0aa4`.
- `GIS-004-20MiB-MANIFEST.json`: 3,949,376-byte archive, reassembly SHA-256 `43acc9006efcdbd61afb29489685c6e181b6dd4c964d7b81c38eecbb5e4c2ec6`.
- `06-ARTIFACT-REGISTRY.json`: private research packages and their source-specific CRS, datum, rights and maturity fields.
- `IMPACT-002-WAVE-001-EXPOSURE-RAW-20261212.tar.gz` and its hash record.
- `UNE-001-PRIVATE-QUALIFICATION-PROFILE.json`, which remains owner-only and is not a public redistribution product.

Provider identifiers and private subscription or UNE access details are intentionally excluded from this public report. No Drive permissions were changed and no restricted raw UNE data was published.

## Notification and UX research reconciliation

The current Apple and WebKit documentation confirms that iPhone/iPadOS Home Screen web apps can use standards-based Web Push, service workers, Notifications API and VAPID without Apple Developer Program membership. Permission must follow direct user interaction. Safari requires an immediate visible notification for an accepted push. Home Screen notifications integrate with Lock Screen, Notification Center and Focus. These facts support the existing NOTIFY-001 decision, but they do not constitute physical-device acceptance.

The existing architecture remains the preferred zero-recurring-cost posture: GitHub Pages for the online-first PWA, a minimal service worker for receipt and deep links, and the existing separately protected Cloudflare Worker/D1 boundary for private subscription state, preferences, event evaluation, deduplication, retries and expired-subscription cleanup. GitHub Actions is retained for validation and data publication, not as the sole time-sensitive notification scheduler. No notification class is enabled by this campaign.

The scientific contract is the important handoff. Every event must carry source role, source identity, location scope, issue/retrieval/valid windows, units, datum, freshness, quality, uncertainty and maturity. A missing, stale, malformed or datum-incompatible source disables that event class rather than generating a false all-clear or cancellation. Portland thresholds cannot be inherited by Camp Ellis or another location.

## Dynamic-model readiness decision

The actual-data dynamic model gate remains closed. A numerical program can be installed and executed against synthetic inputs, but execution alone would not establish calibration, independent validation or operational skill. The current readiness matrix therefore marks terrain, chart geometry, synthetic benchmark software and some forcing evidence as available, while continuous bathymetry, common local vertical control, structural crest data and independent spatial flood validation remain incomplete.

The maximum defensible next modeling step is a bounded research experiment after the missing input gates are improved: retain native source datums, document any transformation, run a benchmark on qualified cells, and compare only to held-out observations. A blended bathymetry surface, local gauge threshold conversion or property-level output must wait for direct control evidence.

## Tests and verification actually executed

This umbrella checkpoint reconciled existing branch evidence and ran local structural validation on the newly published SCI-002 JSON products. It did not falsely relabel prior branch test reports as a fresh full-repository test run.

- `python3 -m json.tool docs/parallel-campaigns/SCI-002-ASSIGNMENT-STATUS.json`: passed.
- `python3 -m json.tool docs/parallel-campaigns/SCI-002-SOURCE-INVENTORY.json`: passed.
- `python3 -m json.tool docs/parallel-campaigns/SCI-002-RELEASE-GATES.json`: passed.
- `git diff --check`: passed.
- Cross-check of all recorded branch heads against refreshed remote refs: passed for the heads in the status matrix.
- Existing reported evidence reviewed: DATA-003 17 chunk checksum matches and 12 archive reassemblies; SCI-001 six chunk checksum matches and TAR integrity; GIS-004 one-chunk reassembly and unzip test; LIVE-001 Python 329, targeted 14 and Node 261; WAVE-001 five benchmark tests; EXPOSURE-001 three tests; FCST-001 focused 26, Python 320 and Node 142; FCST-002 focused 29, Python 341 and Node 261.

The browser-smoke blockers recorded by LIVE-001 and FCST-002 remain environment limitations, not silently converted to passes. Physical iPhone tests remain owner-assisted release gates.

## Exact remaining blockers and next actions

| Blocker | Already attempted | Authoritative alternative | Owner authorization | Prevents | Next executable action |
|---|---|---|---|---|---|
| Continuous local bathymetry | NOAA ENC, USGS 3DHP, W00449, H12726 and prior terrain inventories acquired | USACE navigation/dredging survey retrieval, Maine GeoLibrary or additional NOAA survey/point-store routes | No new correspondence unless required | Actual local dynamic model and wave transformation | Continue alternate public retrieval and preserve only source-qualified coverage; do not interpolate across gaps without a documented method |
| Camp Ellis sensor-zero tie | USGS metadata, SIR 2020-5048 and NOAA VDatum samples reviewed; authorized inquiry pending | USGS/Maine monitoring section, NOAA benchmark control and survey records | Required for new correspondence | Camp Ellis to Portland threshold conversion and common datum model | Await permitted replies and qualify exact instrument continuity and uncertainty |
| Independent flood extent | IMPACT records and 2018 station peaks acquired; ScienceBase/STN endpoint returned 403 | Alternate USGS publication attachments, municipal post-event surveys, permission-cleared aerial/HWM products | Required for restricted data or correspondence | Calibrated or independently validated inundation model | Retry public alternate paths and register only direct spatial evidence |
| UNE reuse rights | Nine stations and 2,467 CSV files profiled; written permission inquiry pending | NERACOOS public datasets, source-specific public metadata | Required before reuse or automated capture | Public UNE display, redistribution and operational use | Await written terms; keep restricted data private |
| Forecast verification cohort | Two real issued runs and observations captured; zero eligible pairs | Public as-issued archive if located, otherwise prospective owner-approved capture | Required before scheduler activation | Forecast skill claim | Preserve exact issue/valid identities and collect only after infrastructure approval |
| Protective feature crest geometry | USACE narrative context reviewed; no machine-readable surveyed geometry | USACE, Maine GeoLibrary, municipal engineering or survey records | Required for restricted sources | Asset-level overtopping and exposure claims | Acquire permission-cleared geometry/elevations and keep narrative-only records separate |
| Physical iPhone acceptance | Browser and artifact protocols documented | Owner-controlled physical device | Explicit owner test session required | Production PWA/push acceptance | Run NOTIFY-002/003/004 first, then obtain owner authorization for NOTIFY-005 |

## Handoff to ENG-007

ENG-007 may consume `SCI-002-SOURCE-INVENTORY.json`, `SCI-002-RELEASE-GATES.json` and `SCI-002-CODEX-INTEGRATION-CONTRACT.md` as research contracts. Each contract identifies whether a product is raw, structurally validated, scientifically qualified, descriptive evidence, synthetic benchmark, hypothetical scenario, actual-site simulation, calibrated, independently validated or operationally qualified. The handoff does not authorize application integration, public redistribution, Worker/D1 changes or production deployment.

## Final disposition

SCI-002 is a durable reconciliation checkpoint with actual source and evidence qualification. It is not a declaration that the scientific campaign is complete. The remaining work is concrete and executable, but the unresolved gates are material. The next progress should come from additional qualified source acquisition, direct vertical-control evidence, independent spatial observations, permission resolution and bounded validation, not from relabeling synthetic or descriptive products as operational intelligence.


# SCI-002 Execution Extension III, external evidence and scientific gate closure

Date: 2026-12-12 UTC, with human-facing times in Eastern Time.

## Result

This extension added targeted external evidence and re-used the existing private derivatives. It did not repeat the 417,175-record MGS bulk acquisition, the 422,154,939-byte terrain archive transfer, or the earlier descriptive inventory.

MGS documentation now supports a defensible source-method description: RTK positioning, approximately 20 m transects, Hydromagic processing, Geoid18B/NAVD88 output context, and 10 m natural-neighbor raster production only where point distribution supports it. The published MGS change-analysis report documents a ±0.10 m threshold for gridded surfaces. That threshold was tested as a conditional sensitivity against the existing point-median screen, not promoted to point-level qualification.

The sensitivity yielded 9,538, 6,005, 4,121 and 2,545 candidate cells at absolute deltas of 0.10, 0.15, 0.20 and 0.30 m respectively. All remain descriptive; qualified change cells remain zero.

## Camp Ellis and bathymetry

NOAA benchmark evidence and USGS station metadata support the identity of the native Camp Ellis NAVD88 context. They do not establish current radar sensor-zero continuity or a survey-backed uncertainty. No Portland MLLW conversion was applied.

A real USACE 2021 Saco River condition survey provides a partial channel-survey route with MLLW depths, NAD83 Maine West control, multibeam/RTK metadata and a reported 5.37 ft MLLW-to-NAVD88 correction. The report does not provide continuous local AOI coverage. The bathymetry gate remains not passed.

## Independent historical validation

USGS/FEMA January/March 2018 HWM, sensor and inundation products were identified as an authoritative independent route, including Camp Ellis event peaks of approximately 8.10 ft on January 4 and 7.81 ft on March 2, 2018. The STN endpoint returned HTTP 403 in this environment, so no HWM geometry was copied and no spatial validation claim was made.

## Modeling and permissions

No new wave or hydrodynamic model run was scientifically justified because continuous bathymetry, common vertical control, structure geometry and independent spatial observations remain incomplete. Prior synthetic benchmarks were not repeated. MGS redistribution and derived-product terms, UNE reuse, and forecast-skill eligibility remain unresolved.

## Published artifacts

- `SCI-002-EXTERNAL-EVIDENCE-EXTENSION-III.json`
- `SCI-002-MGS-NSS-THRESHOLD-SENSITIVITY.json`
- `SCI-002-EXTERNAL-DEPENDENCY-REGISTER.md`
- `SCI-002-ENG-009-COMPACT-DERIVATIVE-HANDOFF-III.json`
- `SCI-002-ENG-009-COMPACT-DERIVATIVE-HANDOFF-III.md`

No production code, main branch, application deployment, external correspondence, Drive permissions or restricted dataset access changed.
