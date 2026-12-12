# ENG-007 GIS-005 reproducibility handoff

The current GIS-005 branch is consumed at `b86a0fd89142a7ca03838d08fc97792d49741586`.
Its compact research package declares 27 hashed artifacts, 25,445,058 total
bytes, and no artifact above the 20 MiB bound. ENG-007 rehashes every
candidate-resident derivative against `research/gis-005/artifact-manifest.json`;
the remaining source-derived files are retained on the GIS branch and are not
silently fabricated or copied into this checkpoint. One resident CSV is from
an older candidate revision and is recorded as a checksum mismatch; this
qualification does not call it current.

The package preserves EPSG:26919 horizontal metadata, NAVD88/Geoid18 context
for terrain products, and native chart datum for ENC values. It does not merge
vertical datums or claim a continuous bathymetric surface. The exact
INFRA-004 private terrain archive remains governed by its ordered chunk
manifest and private-only access policy. The archive is not reacquired or
copied into this branch; the missing `original/aoi-coastline.geojson`
materialization remains an explicit reproducibility gate. No substitute
fixture is created and no dynamic model or production map integration is
authorized.

## ENG-007 evidence

```text
python3 -m unittest tests.test_campaign6_reproducibility
```
This proves the candidate-resident compact derivatives are reproducible and
that its unresolved source-materialization and scientific gates remain visible.
It does not promote GIS-005 to operational qualification.

