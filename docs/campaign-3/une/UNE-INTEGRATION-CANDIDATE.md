# UNE integration candidate boundaries

This document describes the intended shared adapter boundary; it does not
claim that UNE observations are integrated.

## Shared acquisition boundary

`scripts/une_ingest.py` is the common normalization boundary for both products.
An authorized acquisition job should produce a bounded, immutable publication
with:

- station identity from UNE metadata;
- raw-file SHA-256 and source URL;
- original Eastern timestamp and UTC timestamp;
- native variable and unit identity;
- per-variable QC flag and qualification state;
- documented correction version;
- duplicate/rejection counts and temporal coverage;
- license and attribution state.

The USGS Camp Ellis adapter in `scripts/une_usgs.py` is a separate source-native
contract for site `432742070225401`. It preserves variable codes, native units,
qualifiers, offset-bearing timestamps, source-reported site metadata and datum
fields when supplied by NWIS. It rejects site-identity mismatches and keeps the
Camp Ellis threshold state unavailable; Portland thresholds are never copied.
The adapter has only synthetic contract coverage because the managed environment
could not reach NWIS during this checkpoint.

`scripts/une_publication.py` is the shared publication boundary for both
candidate products. It packages one station per bounded dataset, carries source
health for failed stations, assigns a product-local `product_namespace`, and
verifies the complete dataset set and SHA-256 values before activation. Its
tests use synthetic parsed results only; it has not promoted the access-blocked
UNE registry or altered SacoCast production delivery.

The SacoCast candidate should consume only a compact current-observation
summary and station-native freshness fields. It must not modify production
data-delivery, Worker/D1, schedules, subscribers or notification contracts.

The independent Coastal Intelligence Platform should consume the same verified
publication through a product-local dataset namespace, with time-windowed
historical summaries rather than the complete daily archive in the browser.

## Candidate priority

1. `Spotter_RamIsland` — Camp Ellis wave buoy.
2. `Spotter_BiddefordPool` — Biddeford Pool wave buoy.
3. USGS `432742070225401` — Camp Ellis tide gauge, acquired directly from USGS.
4. `Ram_Island` — weather station.
5. `Radar_RamIsland` — wave radar.
6. `Marsh`, `BlueSonde_JordanPoint`, `BlueSonde_OOB`, `BlueSonde_WoodIsland`,
   and `BlueSonde_GRB` after metadata and permissions are qualified.

No wave spectra, swell components, directions, water levels, thresholds,
currents, water-quality advisories or forecast verification results may be
shown until the actual files and station documentation support them.

