# SCI-002-SAC-01: Saco River hydrographic survey and historical vertical-control qualification

**Status:** Registered; pending controlled native preflight. No execution admitted.

**Parent authority:** SCI-002-ASSIGNMENT.md and SCI-002 ready-queue row at coordination commit 8453293830ac9fa30e57165cdba3d9f2130169d7.

**Repository:** nycguy/saco-coast-watch

**Branch:** research/coastal-science-campaign-2

**Exact baseline:** 9cf8348035369f4a9499f7f269b07186f9601614

**Exclusive new write scope:** research/sci-002-saco-river-survey/

**Executor:** Native Work GPT-5.6 Luna High, Standard included usage only.

**Independent planner/reviewer:** Separate regular Chat GPT-6.2 High.

**Execution boundary:** One bounded SCI-002 continuation, not a new parallel science campaign.

## Objective

Acquire and independently qualify the exact USACE hydrographic survey ME_60_SAC_20210721_CS_032 through the newly identified eHydro packaged-download route. Establish its actual sounding inventory, survey identity, coverage, native references, uncertainty and research-use limitations.

Separately reconcile historical Camp Ellis benchmark evidence and determine whether a bounded modeled NOAA VDatum estimate is defensible.

Do not perform site modeling or lift any existing scientific release gate.

## Preflight

Verify the current branch HEAD, absence of a competing science writer, actual prior session termination, exact native model and High reasoning, Standard included allowance, zero purchased credits, authorized public-source access and existing private archive access.

Read AGENTS.md, applicable recovery instructions, existing SCI-002 source inventory, Extension VIII blocked-download evidence, full-backlog qualification ledger and the public source facts summarized in this assignment.

Do not repeat archive recovery or reopen previously exhausted workstreams.

If the required Work execution surface, exact model or permitted download/storage capability is unavailable, stop before admission. Do not substitute Codex or another model automatically.

## Package A: Exact eHydro source acquisition

Target only survey ME_60_SAC_20210721_CS_032.

Use the official USACE eHydro catalogue and its explicitly advertised All Data ZIP route. Establish that the selected package is materially distinct from the previously blocked direct XYZ route.

Before downloading, record:

- Catalogue source and survey identifier.
- Survey and publication dates, project, sheet, survey type and advertised geographic extent.
- Advertised package contents and available metadata.
- Permitted public download route and stated access conditions.
- Available storage and practical package size limits.

Attempt one bounded acquisition of the exact matching package using an existing permitted access mechanism.

No guessed URLs, endpoint enumeration, access-control bypass, proxy workarounds or unchanged retries of the previously blocked XYZ path.

If the package is missing, mismatched, blocked, requires authentication or exceeds authorized resource capacity, record the precise blocker and stop acquisition.

## Package B: Archive integrity and sounding qualification

If actual bytes are acquired:

1. Record the original filename, retrieval timestamp, response status, byte count and full SHA-256.
2. Validate archive structure and CRC integrity. Reject unsafe extraction paths, corrupted members and unexpected executable content.
3. Produce a complete member manifest with filenames, sizes and SHA-256 hashes.
4. Identify actual _a.xyz, _Full.xyz, GDB, GEN, chart and metadata members. Do not assume any advertised format exists.
5. Independently reconcile package identity against the survey chart, metadata and feature attributes.
6. Determine whether _a.xyz represents sorted or shoal-biased soundings and whether _Full.xyz contains genuinely higher-density survey support. Verify actual semantics rather than relying on filenames.
7. Record native horizontal CRS, vertical datum, tidal realization, horizontal and vertical units, sounding sign convention, acquisition method, survey quality, stated accuracy and uncertainty.
8. Report missing metadata as unknown. Do not infer survey-grade accuracy from coordinate precision or point density.
9. Inspect GDB layers, GEN geometry and XYZ records using existing permitted readers. Distinguish absent content from an unavailable parser.

Preserve original coordinates and elevations. Do not merge or transform the source data at this stage.

## Package C: Coverage and scientific usefulness

Using the verified existing Saco Pilot AOI and applicable research-domain geometry, calculate:

- Actual valid sounding counts, duplicates, malformed and excluded records.
- Native bounds, survey footprint and AOI overlap.
- _a versus _Full density and spatial support differences.
- River channel, entrance, jetty-adjacent and nearshore coverage.
- Occupied cells and uncovered areas at explicitly documented analytical grid sizes.
- Overlap and gaps relative to the existing qualified terrain/bathymetry inventory.

Use the same AOI denominator when comparing products. Distinguish point-supported coverage, survey footprint and continuous surface coverage.

Do not interpret a convex hull, GEN boundary or interpolated surface as proof that the enclosed seabed was measured.

Do not infer 2026 seabed conditions from a July 2021 survey.

## Package D: Historical vertical-control evidence

Build a separate source and dependency ledger for:

- NOAA CO-OPS station 8418606.
- Historical monument 8606 A 1991, also referenced as 8606A.
- Corps Appendix H reported elevation of 10.36 ft NAVD88.
- NOAA published monument elevation of 4.799 m above MLLW.
- The July 2021 survey chart's reported 5.37 ft correction.
- Candidate control records SAC-2782 G-001 Note 3, R&H 4508 and TBM New Bay.
- Current USGS Camp Ellis radar station 432742070225401.

Verify monument stamping, location, agency identity, survey date, units, vertical reference, leveling method, uncertainty, evidence lineage and monument stability wherever records exist.

Use the public source facts summarized here and directly identified, accessible public records only. Do not initiate new outreach.

Calculate the conditional historical offset using verified unit conversions. Record the equation, direction, assumptions and rounding sensitivity.

If the reported values refer to the same stable monument and compatible vertical references, the nominal relationship is approximately:

4.799 m / 0.3048 − 10.36 ft ≈ 5.3848 ft.

For upward-positive elevations under that conditional relationship, NAVD88 elevation equals local MLLW-referenced elevation minus approximately 5.385 ft.

Do not apply this expression to positive-down sounding depths without separately resolving their sign convention.

Determine whether the chart correction and Appendix H elevation share the same underlying control source. Numerical agreement alone is not independent corroboration.

Preserve NOAA's reported absence of a measured NAVD88 tie at station 8418606.

Do not establish or infer current USGS radar zero, installation offset or sensor continuity from these historical records.

## Package E: Conditional modeled VDatum estimate

Proceed only if exact representative locations, input/output vertical references, horizontal datum, tidal epoch, supported transformation region and documented uncertainty can be established.

Use only an existing, permitted NOAA VDatum execution route requiring no additional access, account, installation or expenditure.

Evaluate a small bounded set of representative locations, including the verified survey extent and monument location if available. Record the exact VDatum version, regional grids, coordinates, horizontal and vertical reference systems, units, transformation direction, returned uncertainty and applicable warnings.

Keep VDatum results in a separate modeled-estimate ledger.

Compare the modeled relationship with the historical conditional offset only as a consistency assessment. Investigate discrepancies without tuning the model to reproduce the chart correction.

Do not treat VDatum as independent leveling evidence, a NOAA-measured station tie or a USGS radar calibration.

Do not convert the full sounding archive, merge terrain and bathymetry, or create an operational elevation transform.

If the transformation is unsupported, outside valid coverage, missing uncertainty or blocked by the execution environment, record that limitation and stop this subpackage.

## Permitted deliverables

Under research/sci-002-saco-river-survey/ only:

- README.md
- SCI-002-SAC-01-REPORT.md
- ENG-009-RESEARCH-HANDOFF.md
- results/source-manifest.json
- results/package-inventory.json
- results/sounding-coverage-qc.json
- results/vertical-control-evidence.json
- results/vdatum-modeled-estimates.json, only if qualified
- results/gate-disposition.json
- scripts/ and tests/ for reproducible qualification

Optional compact coverage figures may be published only if source-specific rights permit.

Retain all raw survey files, full coordinate inventories, geodatabases and correspondence in existing authorized private storage. Use the established INFRA-004 ordered, hash-verified chunk procedure if needed and permitted.

Do not publish raw data, private storage identifiers, signed URLs, correspondence contents or restricted derivatives in the public repository.

## Acceptance and closeout

Pass acquisition only when actual matching archive bytes and integrity are verified.

Pass structural qualification only when actual member contents, records, native references and coverage are reproducibly characterized.

Assess uncertainty, redistribution and derivative-use rights independently of structural validity.

Classify historical datum evidence as confirmed source fact, conditional relationship, modeled estimate or unresolved.

Keep continuous bathymetry, common vertical control, current radar sensor-zero, independent spatial validation and operational modeling gates open unless separately reviewed and formally accepted.

Run focused deterministic tests for archive validation, survey identity, unit conversion, sounding sign, coverage accounting, missing metadata and datum-evidence classification.

Publish actual commands, test results, output hashes, sanitized private archive verification and one immutable remote checkpoint.

Return to independent GPT-6.2 High review. Jarvis owns register reconciliation; the executor must not modify coordination records.

Stop when this bounded evidence package is complete or its distinct permitted routes are exhausted.

## Absolute restrictions

Verify current platform/model/cost eligibility outside this assignment before launch. No repeated blocked routes, security workarounds, new authentication, model substitutions, account or permission changes, paid services, new outreach, scheduling, CI activation, raw public data publication, site modeling, application changes, production changes or release-gate promotion.

Public references: [2021 USACE survey chart](https://www.nae.usace.army.mil/Portals/74/docs/Navigation/ME/SAC/ME_60_SAC_20210721_CS_032.PDF), [Corps Appendix H](https://www.nae.usace.army.mil/portals/74/docs/topics/campellis/appendixhdraft.pdf#page=15), and [NOAA station benchmark sheet](https://tidesandcurrents.noaa.gov/benchmarks/8418606.html).
