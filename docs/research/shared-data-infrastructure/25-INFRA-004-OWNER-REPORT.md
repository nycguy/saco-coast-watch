# INFRA-004 Owner Report

- Assignment ID: INFRA-004
- Branch: `research/shared-data-infrastructure`
- Execution date: 2026-12-12
- Checkpoint: `completed_bounded_chunk_transfer_and_scientific_validation`
- Production impact: none

## Outcome

INFRA-004 is complete for the existing private terrain archive. The existing six source objects were not reacquired, repackaged, moved, replaced, deleted or shared. The 21 bounded Drive objects were independently fetched through fresh authenticated Google Drive file references and materialized separately in the execution workspace.

No private Drive identifiers, signed URLs, credentials or restricted source bytes are included in this report.

## Transfer and reassembly verification

The ordered manifest in `22-TERRAIN-20MIB-CHUNK-MANIFEST.json` was used as the verification contract.

- Fresh private Drive objects retrieved: 21 of 21
- Provider metadata size checks: 21 of 21 passed
- Provider metadata SHA-256 checks: 21 of 21 passed
- Provider visibility checks: 21 of 21 remained private with the recorded parent folder
- Retrieved byte-size checks: 21 of 21 passed
- Retrieved SHA-256 checks: 21 of 21 passed
- Sequence order: 00 through 20
- Sequences 00 through 19: 20,971,520 bytes each
- Sequence 20: 2,724,539 bytes
- Reassembled archive size: 422,154,939 bytes
- Reassembled archive SHA-256: `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`
- Expected archive SHA-256: exact match
- ZIP integrity: passed

One additional local sequence-00 connector probe was excluded from the qualified 21-part reassembly; it was not a second provider object and did not alter Drive state.

## Safe extraction

The archive was validated before extraction. A path-constrained extractor rejected absolute paths, drive-qualified paths, traversal components and symlink entries before writing any member.

- ZIP entries: 252
- Regular files extracted: 226
- Directories extracted: 26
- Unsafe entries: 0
- Uncompressed bytes: 444,098,347

## Scientific-content validation

- Required terrain, bathymetry, scenario, native-product, checkpoint and validation documents: present
- JSON files: 19 of 19 parsed
- XML files: 7 of 7 parsed
- GeoJSON files: 17 of 17 parsed; 15,109 features; no missing geometry members
- CSV files: 10 of 10 non-empty and readable
- GeoTIFFs: 114 of 114 opened successfully with GDAL
- BAG files: 2 of 2 opened successfully with the BAG driver
- Scenario levels: 0.0, 0.5, 1.0, 1.5 and 2.0 m NAVD88; all are labelled hypothetical static scenarios
- Pilot 01 native terrain: EPSG:26919, 2,541 x 2,888 cells, 1 m pixels
- 10 m terrain/scenario products: EPSG:6348, 1,000 x 1,000 cells, 10 m pixels
- Primary extent metadata: EPSG:6348 and NAVD88/Geoid18 context
- BAG horizontal/vertical references: WGS 84 / UTM zone 19N with MLLW depth (EPSG:32619 / EPSG:5866)
- MLLW-to-NAVD88 direct merge prohibition: present and preserved in the archive metadata

The six 2014 NAE rasters are readable NAD83(2011) geographic products (EPSG:6318) with approximately 1 m ground-scale degree pixels; they are not listed as the primary terrain surfaces. Five MGS GeoJSON extracts have no top-level CRS member, while the accompanying metadata identifies their source geometry as EPSG:26919. These are recorded as provenance/handling limitations, not silently normalized.

GDAL emitted a non-fatal `cornerPoints not consistent with resolution given in metadata` warning for both BAG files. The warning is retained as an explicit finding.

The archive's included unit tests were also inspected: three dependency-free tests passed. Three additional tests could not import optional `shapely` or `rasterio` in this execution environment; no dependency installation or source modification was performed.

## Scientific limits preserved

This verifies the archive's integrity, extractability, documented product structure, CRS/datum metadata and bounded transfer. It does not establish a local gauge-to-terrain vertical transformation, dynamic flood-model calibration, event-specific spatial validation, or production release qualification. The existing NAVD88/Geoid18, MLLW and native-gage-height restrictions remain in force.

## Restrictions

No main, production, Worker, D1, schedule, notification, subscriber or deployment state was changed. No source acquisition or repackaging was repeated. No Drive sharing or organization state was changed.
