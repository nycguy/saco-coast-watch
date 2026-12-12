# SCI-002 incremental handoff, 2026-12-12

This checkpoint resumes SCI-002 from `172fad9c74b16c3dac95e55b0ddb2a7f3f728c74` and records two independently verified results for ENG-008.

## Handoff A: exact GIS-005 archive

The private INFRA-004 terrain archive was retrieved through the authorized
Drive connector. All 21 ordered chunks, each no larger than 20 MiB, matched the
private manifest. Reassembly reproduced 422,154,939 bytes and SHA-256
`7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`.

The previously inaccessible `original/aoi-coastline.geojson` was materialized
from the archive and hashed as
`588d12234147a679ef75bc4889a14a90cb8f4e7b031684c3dc19e9b401ca8ac0`.
The archived AOI test suite passed all four tests. The archived AOI generator
was executed and regenerated the primary Saco Pilot AOI exactly at a 1 mm
geometry tolerance, with area difference 0.0 m². This clears the narrow
transport/materialization blocker reported by ENG-007. It does not clear
continuous bathymetry, common datum, dynamic modeling or independent
validation gates.

## Handoff B: MGS Nearshore Survey System

The MGS FeatureServer was acquired with complete object-ID sets and ordered
2,000-record pages:

| Scope | Records |
| --- | ---: |
| Camp Ellis | 59,319 |
| Saco | 320,186 |
| Other records in the exact GIS-005 computational-domain envelope | 37,670 |
| Total | 417,175 |

Structural QC passed with 417,175 unique object IDs, zero duplicate IDs, zero
missing geometry/elevation/timestamps and zero geometry/Easting/Northing
mismatches over 0.01 m. Exact point-in-polygon classification found 202,688
records in the primary AOI and 412,677 in the computational domain.

The source is EPSG:26919 with `Elev_m_NAVD` in metres. The source remains in
its documented NAVD88/Geoid18B context, with no transformation to MLLW or to a
Camp Ellis sensor zero. The full raw response archive, metadata and normalized
records are private. The public branch contains code, compact evidence, hashes
and a standalone point-cloud exhibit only.

## Research products

- Deterministic acquisition and retry/paging code.
- Four deterministic acquisition tests.
- Research-only HTML point cloud with beach/year filters, native units and
  explicit empty unsurveyed gaps.
- 10 m same-cell descriptive overlap screen with 21,034 candidate cells. Raw
  deltas range from -1.970 to 2.709 m, but the result is not qualified seabed
  change because a survey-specific error budget and stable-footprint rule are
  not established.

## ENG-008 contract and remaining science

ENG-008 may consume the exact GIS-005 recovery evidence and MGS source/coverage
contract for candidate review, fixtures and research visualization. It must
not publish private raw records, Drive IDs, signed URLs, or promote the point
cloud or change screen to production science.

SCI-002 continues with continuous bathymetry and Camp Ellis sensor-zero
continuity first, followed by independent historical flood geometry, wave and
structure evidence, monitoring permissions and forecast verification. No
production, `main`, Worker, D1, schedule, subscriber, notification or external
correspondence change was made.
