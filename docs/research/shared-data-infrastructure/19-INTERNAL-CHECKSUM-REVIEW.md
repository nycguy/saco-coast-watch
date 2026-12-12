# Internal Checksum Review

Artifact reviewed: `research-handoff-saco-pilot-01-phase-iii-portable.zip`

## Results

- ZIP container integrity: passed.
- Portable package files required by `qualify_artifact.py`: present and processed.
- `checksums/phase3-derived.sha256`: portable documentation and compact derived files passed; one referenced large raster was absent because it belongs to the representative-data package.
- `checksums/derived-and-metadata.sha256`: metadata and compact products passed; referenced charts and large raster products were absent, and three compact vector entries did not match the portable package scope.
- `checksums/source-metadata.sha256`: entries reference paths rooted at the complete research tree and are absent from the portable package layout.
- `checksums/vector-acquisitions.sha256`: original vector acquisitions are absent from the portable package by design.

## Interpretation

The retrieved object is verified as the exact portable ZIP that was stored in Drive. It is not a complete representative-data archive. The separate representative-data ZIP must be transferred and qualified independently before any claim is made about raw raster, bathymetry, vector acquisition, or full checksum coverage.

