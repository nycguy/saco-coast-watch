# Scientific validation

## Completed evidence

- Source endpoints were queried and response metadata preserved.
- Raw acquired files were hashed.
- 1 m source characteristics were inspected with GDAL.
- 10 m derived terrain preserved source provenance.
- Synthetic known-answer connectivity tests passed.
- Actual road profiles and static scenarios were generated.

## Not yet passed

- No local gauge-to-terrain vertical transformation has been validated.
- No event-specific georeferenced January 2024 high-water-mark set was
  acquired.
- No independent spatial flood-extent validation exists.
- No dynamic model calibration exists.
- Stormwater, culvert, tide-gate, seawall and bridge inventories are incomplete.
- Physical iPhone/browser map validation is not part of this research branch.

## Release gates

M6 requires integrated data-contract, artifact and browser evidence. M7
requires durable scientific evidence, release procedures and independent
review. M8 requires independent live deployment verification. This branch is
not promoted beyond actual-data M5 and research-prototype M4/M5.
