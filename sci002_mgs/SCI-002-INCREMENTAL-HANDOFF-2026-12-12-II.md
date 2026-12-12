# SCI-002 incremental handoff II, 2026-12-12

This checkpoint continues SCI-002 from `71180294d32fba2334d637ac956296ea2e8b0f03`. It does not repeat the MGS bulk acquisition or the 422,154,939-byte terrain archive recovery.

## ENG-009 AOI and source handoff

The exact AOI lineage is reconciled in:

- `sci002_mgs/SCI-002-AOI-LINEAGE-ENG-009.json`
- `sci002_mgs/SCI-002-AOI-LINEAGE-ENG-009.md`

Verified findings:

- Phase II primary land geometry and Phase III land-exposure geometry match exactly at 73 vertices and 0 m maximum coordinate difference.
- The retained land geometry is 0.6296849141 km².
- The Phase III primary land-water research geometry is 2.4466389018 km², including 1.8169539877 km² of derived water geometry.
- Phase II and Phase III computational domains are distinct: 98.1834140102 km² versus 113.5810033930 km².
- The GIS-005 27-entry manifest disposition is explicit: 19 exact candidate hash matches, one stale road-profile CSV, and seven branch-only omissions.
- The private terrain archive remains 422,154,939 bytes with SHA-256 `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`.

ENG-009 should reassemble the existing private chunks, rerun the source-materialization tests, and verify the 27-entry manifest before consuming any private source bytes. No engineering branch was edited.

## MGS scientific qualification

The existing private MGS archive was reassembled and verified at:

- 35,018,111 bytes
- SHA-256 `6ce317f99e3376911d77f31c5c07c0d0f404d0e4cca3f4a94e88005b263febee`

The qualification record is:

- `sci002_mgs/SCI-002-MGS-SURVEY-QUALIFICATION.json`
- `sci002_mgs/SCI-002-MGS-SURVEY-QUALIFICATION.md`

Actual results:

- 417,175 unique records
- 202,688 primary-AOI records
- 412,677 computational-domain records
- 41 date-based event segments
- 22 adjacent-event pairs with robust same-cell overlap
- 1,318 descriptive 10 m same-cell comparisons
- 0 qualified seabed-change cells

The public schema lacks source-specific accuracy, instrument, processing, tidal-correction, stable-footprint, and rights metadata. The descriptive deltas are therefore not released as geomorphic change, calibration, or forecast evidence.

## Other scientific gates

No new unsupported bathymetry, Camp Ellis datum transformation, flood extent, wave hindcast, protective-structure geometry, forecast skill, or restricted UNE data was promoted. Existing evidence remains governed by the registered partial gates:

- continuous local bathymetry: not passed
- direct Camp Ellis sensor-zero tie: not passed
- independent georeferenced flood validation: not passed
- dynamic model readiness: not passed
- eligible forecast pairs: 0
- UNE redistribution permissions: unresolved
- production state: unchanged

The remaining work is to pursue permission-cleared source metadata and missing physical evidence, and to publish further incremental handoffs only when actual data or reproducible computation supports them.
