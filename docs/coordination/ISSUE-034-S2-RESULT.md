# ISSUE-034-S2 Result — Scientific Data Qualification, Map Enhancement and Release

- Assignment: ISSUE-034 / ISSUE-034-S2
- Status: substantial implementation and evidence checkpoint published; release blocked by explicit scientific, browser and independent-review gates
- Execution environment: Codex included cloud environment `68420c21730c8191bf46465a90bc620d`, repository checkout `/workspace/saco-coast-watch`
- Actual model: not exposed by the execution environment; recorded as unknown rather than inferred
- Branch: `codex/recovery-034-inundation-compact`
- S1 parent/current starting remote SHA: `7da9f5197e61268a81d91ed54260c9c7715934a7`
- Local starting checkpoint: `141040e8` (`Advance ISSUE-034 with reusable terrain artifact adapter`)
- Local ending SHA: `8981b3d3a10d9f7c8ff3120224f967eac3d8cc6e`
- Published ending SHA: `a18d8900fd0274b778e4d0619bd3600c1f727e63`
- Pull request: [#35](https://github.com/nycguy/saco-coast-watch/pull/35)
- Recovery issue: [#34](https://github.com/nycguy/saco-coast-watch/issues/34)

## Completed implementation

The explorer preserves the S1 97-scenario, half-inch dynamic threshold adapter and adds a visible scientific evidence panel.

Changed files in the S2 commit:

- `prototypes/inundation-explorer/app.js`
- `prototypes/inundation-explorer/index.html`
- `prototypes/inundation-explorer/styles.css`
- `prototypes/inundation-explorer/source-qualification.json`
- `prototypes/inundation-explorer/road-evidence.json`
- `tests/test_inundation_explorer.py`

The UI continues to support 11–15 ft NAVD88 in 0.5 inch increments (97 scenarios), selected-layer loading, request cancellation, overlay persistence, building and parcel overlays, permanent-water exclusion policy without an ocean-connectivity requirement, and an explicit static-screening/not-a-forecast boundary. The new evidence panel reports the active map lineage separately from qualified source candidates and labels road results as terrain-centerline evidence rather than pavement or drainage survey.

## Verified scientific findings

### Terrain and LiDAR

- USGS 1 Meter South Coastal Maine 2020 A20 was identified as a public 1 m DEM candidate covering the Saco area. The recovered National Map product identifies `ME_SouthCoastal_2020_A20` and the `x38y482` tile, EPSG:26919, but does not establish flight/acquisition date, point density or a stated vertical accuracy. Its 2021-12-02 publication date is not treated as collection date.
- NOAA NGS Topobathy Lidar Coastal Maine collection `10423` was recovered from project metadata. The metadata states flights from 2022-10-06 through 2023-12-16, 1 m COG DEMs, ellipsoid-to-geoid transformation using Geoid18, NAVD88, and classes 2 (ground), 40 (submerged topography) and 43 (submerged object). Recovered block values report NVA 0.022–0.071 m and VVA 0.124–0.353 m at 95%; these are source report values, not an application-wide uncertainty claim.
- NOAA's public catalog records final LAS 1.4 point data and a public LAZ distribution root, but no point cloud was downloaded during this included-only execution.
- 2014 USACE NAE Topobathy Lidar collection `4911` was recovered as an older comparison source: Saco River collection dates 2014-11-10 through 2014-11-15, 1 m product, NAVD88/Geoid12A metadata, and reported 95% vertical accuracy of 9.5 cm topographic, 12.5 cm shallow bathymetric and 20 cm deep bathymetric. Public classified LAS is catalogued through NOAA Digital Coast; it was not acquired here.
- Maine OGIS 2024 and statewide ImageServer metadata were recovered as service candidates. Service metadata gives 1 m resolution and NAVD_1988 for the 2024 service, but not the collection vintage or accuracy needed to replace the active preliminary polygons.
- The existing 97 threshold polygons are still the immutable `inundation-review-public` artifacts at `0a0540a2059ffc0d8661dee56d0c089f60605fe8`. The qualified source records do not retroactively change their lineage. A compact-grid renderer exists and is exercised by the fixture, but no source-qualified Ferry Beach/Camp Ellis grid is present in this checkout. Retaining the fallback is the scientifically safer choice until a grid is regenerated and compared.

Source records and immutable research references are in `prototypes/inundation-explorer/source-qualification.json`.

### Roads and drainage

Recovered evidence includes:

- Island View Avenue: 163 native 1 m terrain-centerline samples, 2.90–7.00 m NAVD88.
- Island View Street: 115 samples, 3.54–4.89 m NAVD88; the recovered identity audit resolves a 0.17 m derivative discrepancy as distinct sample locations/direction handling, not pavement evidence.
- Camp Ellis Avenue: three recovered Saco segments, 10 m profile sampling, 2.439645–3.028433 m NAVD88.
- Eagle Avenue: 171 samples, 2.68–5.67 m NAVD88.
- Surf Street: 873 samples across 12 segments, 3.32–5.79 m NAVD88.

These values are reproducible terrain-centerline profiles. They do not establish crown, gutter, catch basin, culvert, driveway, closure or surveyed pavement elevations. The recovered archive reports no classified point cloud. One-metre cross sections, static accumulation areas, and infrastructure locations remain unverified and are not asserted by the UI. Private eyewitness reports and photographs were not used or published.

## Tests and browser qualification

Passed:

- `python3 -m unittest discover -s tests -q`: 232 passed.
- `node --test tests/*.mjs alerts/test/*.test.mjs`: 36 passed.
- Focused explorer contract: 9 passed.
- `node --check prototypes/inundation-explorer/app.js`.
- `python3 -m py_compile prototypes/inundation-explorer/*.py`.
- `git diff --check`.
- `bash scripts/validate-local.sh` assembled the validation artifact and passed repository contract checks.

The local validation browser/HTTP phase ended with exit 7 because the managed environment could not bind or connect to port 8765. The earlier file-URL browser policy also blocked a local candidate. Therefore no browser pass, mobile viewport pass, or physical iOS Safari pass is claimed. The app's responsive markup and controls are covered by static contracts only.

## Resource and billing audit

- GitHub Actions workflow runs for the S2 commit: 0 for `push`; 0 for `pull_request`.
- No Actions run was initiated, rerun or edited.
- No paid service, credit, external data download, production deployment, merge, workflow-trigger change or production safeguard change occurred.
- Development, research reconciliation and testing used the included Codex environment and previously recovered repository artifacts.
- GitHub billing, runner-minute, artifact-storage and included Codex-capacity telemetry were not exposed through the available connections. This is an observability limitation, not a claim of zero historical repository usage. No incremental charge is verified or authorized.

## Independent review and release

Independent scientific/engineering review was not available in this execution and remains required by the framework. The PR remains draft and must not be merged or deployed. The existing public map was left unchanged; no public review URL is claimed.

Open release gates:

1. Independent substantive review.
2. Supported browser/mobile qualification, including a real served HTTPS candidate and explicit distinction between viewport emulation and physical iOS Safari.
3. Source-qualified compact grid regenerated from an identified source, or an independently justified decision to retain the threshold fallback.
4. USGS acquisition-date, point-density and accuracy closure.
5. Original point-cloud acquisition or a durable, independently verified non-acquisition record.
6. Independent permanent-water spatial QA.
7. Municipal AxisGIS/vector source and rights/vintage qualification.
8. Road/pavement/drainage evidence from authoritative infrastructure or survey data.

## Orchestration and handoff

The prior completion was not discoverable because its implementation/checkpoint/report were not all published to the durable GitHub control plane. This S2 execution corrected that failure by publishing the implementation commit, updating PR #35, commenting on issue #34, and writing this report on `ops/project-coordination`. The current evidence does not prove whether the earlier failure was caused by missing instructions, permissions, connectivity, branch publication, admission gates or controller architecture; those causes remain an INFRA-006 investigation item. Recommended controls are durable per-assignment report-path requirements, atomic commit/ref/report reconciliation, expected-head leases, explicit terminal blocker publication, and watchdog detection of a completed session without a GitHub handoff. The authoritative engineering framework was not modified.

## Recommended successor

ISSUE-034-S3 should be admitted only after independent scope review and an included-only cost check. Its first deliverable should be a source-qualified compact DEM generation/comparison and served browser acceptance package; it should not start with another planning-only report. No successor assignment is required for work independently eligible within S2, but the listed release gates cannot be self-approved by this implementation session.
