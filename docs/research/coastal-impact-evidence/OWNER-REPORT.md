# IMPACT-001 Owner Report

Date: 2026-12-12  
Branch: `research/coastal-impact-evidence`  
Baseline: `049e4235d4dceb6f6c2ce65e7efc75be4da8bf39`  
Scope: research only; no production, `main`, Worker/D1, schedule, subscriber, notification or deployment changes.

## Result

IMPACT-001 produced a compact, source-linked historical coastal impact library covering the December 23, 2022 Winter Storm Elliott impact period and the January 10 and January 13, 2024 coastal storms. The current package contains 12 evidence records, 4 event dossiers, 8 calibration/validation candidates and 17 provenance-registered sources.

The strongest independent calibration candidate is the UNE Camp Ellis dune survey metadata and derived change record. It reports survey-derived dune-area and dune-volume change across pre-storm, post-storm and recovery windows. The underlying orthomosaics, DEMs and processing reports remain rights-gated and were not copied to the public repository.

The strongest local asset record is the municipal New Salt Road reconstruction record in Old Orchard Beach for December 2022. The strongest January local response records are the official Old Orchard Beach road-closure notice and state declaration material describing the Ocean Park evacuation response. The City of Saco shoreline summary is useful corridor evidence, but its underlying transects and uncertainty are not attached.

## Evidence and limits

The package preserves geographic and temporal precision honestly. Most official reports identify a municipality, neighborhood or named road rather than a survey point. Geometry is therefore null unless the source itself provides usable spatial coordinates. Reported three-foot water and one-to-three-foot regional inundation ranges remain source-qualified reports, not mapped depths. Planned road restrictions remain labeled as protective actions, not observed flooding.

Copyrighted Press Herald and Spectrum reports are included only as link-only secondary leads. No article text or photograph was republished. UNE raw research files and imagery are not redistributed. Official and municipal source excerpts are retained in the private archive package as provenance aids, while the public branch contains derived summaries and source links.

## Private archive handoff

An `IMPACT-001-private-evidence-package-final.zip` package was created from the machine-readable records, source register, source captures, validation script and permitted text excerpts. It is stored in the private `SacoCast Research Data/10_HISTORICAL_EVIDENCE` folder as one verified chunk under the 20 MiB limit. The package is 18,434 bytes and its SHA-256 is `70950c20b7b15a8119a147fb1a8153599180df062ad2481a5df9e6446310850f`. The uploaded object was independently fetched from Drive and matched both byte count and SHA-256. Earlier package versions were preserved. The public repository records the archive name, chunk limit and SHA-256, but not private Drive identifiers.

## Validation

- `python scripts/validate_impact_evidence.py`: passed.
- `python tests/test_impact_evidence.py`: passed, 3 tests.
- `pytest`: unavailable in the execution environment; the equivalent standard-library test entry point was used.
- JSON parsing for all five machine-readable files: passed.
- Provenance, event join, rights and no-inferred-footprint gates: passed.
- Private archive chunk size: below 20 MiB.
- Private Drive retrieval: 18,434 bytes and SHA-256 match passed.

## Remaining blockers

1. Recover the exact UNE reports, orthomosaics, DEMs and processing metadata under a confirmed redistribution or private-research basis.
2. Recover the Peter Slovinsky/MGS transect or survey product behind the City of Saco 13-foot erosion and 96-foot overwash summary.
3. Obtain official local closure logs, road linework and high-water marks for Camp Ellis, Ocean Park, Biddeford Pool and New Salt Road.
4. Obtain georeferenced DMR/MGS post-storm imagery or a public metadata index for the January 2024 aerial surveys.
5. Do not run a calibrated dynamic hindcast until at least one spatially independent impact dataset and a Camp Ellis datum tie are qualified.

## Checkpoint

The final public checkpoint is the commit that adds this report, the machine-readable catalog and deterministic validation. The coordination register is updated in a separate master-register commit after the task checkpoint is remotely verified. The branch remains isolated and no production release is authorized.
