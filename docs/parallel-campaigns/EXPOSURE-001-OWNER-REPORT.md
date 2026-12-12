# EXPOSURE-001 owner report

Date: 2026-12-12 UTC  
Branch: `research/coastal-infrastructure-exposure`

## Result

EXPOSURE-001 acquired and qualified a bounded MaineDOT public-infrastructure
inventory for the Saco Bay study envelope. The compact catalog contains 73
bridges, 22 large culverts and 94 cross-culverts, with source record IDs,
stable snapshot asset IDs, source-native geometry and selected source
attributes. A separate road-context layer contains 4,343 public-road segments.

The products are inventory intelligence, not an exposure or risk score. No
current condition, closure, damage, ownership, capacity, flood status or road
safety conclusion is inferred.

## Geographic coverage and joins

The extraction envelope was west -70.50, south 43.40, east -70.25, north
43.60, in EPSG:4326. All source features passed geometry and coordinate
validation. Asset IDs are namespaced by source and source record. MaineDOT
road `OBJECTID` is used for a unique road snapshot record ID because the
MaineDOT `link_id` is not unique across the returned road segments.

There are 328 exact inventory-to-road relationships through source `link_id`
where the relationship is represented by the source records. These are
qualified record relationships only. They are not proximity joins, flood
observations or evidence that a linked asset was impacted by a historical
storm.

## Protective features

The USACE Saco River public page was reviewed as authoritative context. It
describes three small stone jetties and a 6,600-foot entrance breakwater. The
official source was link-only in this environment and did not provide a
permission-cleared, machine-readable geometry/crest dataset in this pass. No
protective feature was fabricated from a narrative or added as a measured GIS
asset. The missing geometry and vertical-control requirements are recorded for
WAVE-001.

## Reuse of prior GIS work

GIS-005 terrain, elevation profiles and 145 road low-point candidates remain
separate products. EXPOSURE-001 does not recreate terrain analysis. The
integration contract specifies how later work can connect exact asset IDs to
GIS-005 context and IMPACT-002 event evidence without converting proximity
into observed impact.

## Verification

```text
python3 scripts/build_exposure_001.py --input-root work/source/exposure --output-root research/exposure-001/data
{"assets": 189, "roads": 4343, "exact_link_joins": 328}

python3 -m unittest tests/test_exposure_001.py -v
3 tests passed
```

## Remaining blockers

- No authoritative machine-readable geometry and crest elevations for the
  Camp Ellis breakwater, jetties, seawalls, revetments or dunes were acquired.
- Public drainage, municipal asset and beach-access coverage is incomplete;
  absence from this bounded MaineDOT inventory is not evidence of absence.
- GIS-005 source archive and vertical datum products remain context inputs and
  must not be merged with NOAA chart datum without the registered datum rules.
- No asset-level flood exposure, condition, damage, closure, safety or
  property-level inference is supported.

No production, `main`, schedule, notification, Worker/D1, or deployment state
changed.
