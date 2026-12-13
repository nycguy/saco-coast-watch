# SCI-002 Extension VI: Evidence recovery and scientific gate closure

## Checkpoint purpose

Extension VI first recovered the missing Extension V artifact tree from the
immutable `73cb0253fbcfef6b56280a583c24b0ac43c813ee` checkpoint. The corrected
producer handoff is bound to `2daf200486ed6dd52ad6907f8de45906d4459d95`, with
the artifact correction commit at
`e738631d0578254ab79b61042050bd6723af8bc4`.

The complete Extension VI compact handoff is currently bound to
`a90cb7662c8b3e21d0cb1141b86fd8a25f386f8d`.

The corrected AOI-wide road result is closed at 76 AOI-clipped segments and 30
named roads. Its promoted modeled line-intersection totals are HAT 3.174 m,
HAT+1.6 163.851 m and HAT+3.9 2383.505 m. The earlier report values of HAT
0.0 m and HAT+1.6 141.6 m are retained as reconciliation history, not as
current results.

## New actual evidence

The full-AOI infrastructure derivative now covers the public Climate Ready
Coast building-footprint and tidal-crossing layers in addition to the corrected
road scenario result. The envelope retrieval returned 446 building records;
exact AOI intersection retained 361 footprints covering 52,084.82 m² in the
requested EPSG:26919 geometry. The source vulnerability score distribution is
preserved without recalculating it as SacoCast risk. One current tidal crossing
record is independently linked to Ferry Rd at MCP 297, with the source marking
it as currently tidal and restricted. The critical-building point layer
returned an empty exact-AOI result, which is recorded as an empty query rather
than as proof of facility absence.

The operational addendum records a fresh USGS NWIS instantaneous-value
retrieval for Camp Ellis site `432742070225401`, parameter `00065`. Both the
JSON and RDB service responses returned HTTP 200. The returned record is
`-3.68 ft`, timestamped `2026-12-12T20:48:00-05:00`, with USGS method metadata
identifying feet above NAVD88, radar, and qualifier `P` for provisional data.
This is a qualified live snapshot, not a continuous series or flood claim.

The historical addendum independently records the official USGS 2020-5048
table anchors for Camp Ellis: 8.10 ft NAVD88 at 12:36 on January 4, 2018, and
7.81 ft NAVD88 at 11:30 on March 2, 2018. The underlying USGS data-release
catalog was identified, but direct programmatic retrieval returned HTTP 403 in
this environment. No access-control bypass or restricted raw-data publication
was attempted.

The NOAA H08258 landing page and H93 metadata were also retrieved directly.
Both use the native phrase `Mean Low Water`, with H93 vertical-datum code
`02`; the retrieved metadata does not use the literal `MLLW`. The corrected
interpretation is therefore source fidelity: preserve `Mean Low Water`, do not
silently normalize it to `MLLW`, and do not apply a vertical transformation.
The directly retrieved A93 archive parsed to 2,295 known soundings, with values
from -1.8 m to 12.2 m, without a datum conversion. This resolves the wording
discrepancy while leaving the local vertical-tie and continuous-bathymetry
gates open.

## Gate disposition

These additions improve actual source qualification and independent historical
anchoring, but they do not close the scientific gates. Continuous modern
bathymetry, Camp Ellis sensor-zero control, independent spatial HWM/closure
geometry, forecast-skill cohorts, native datum relationships and
source-specific redistribution permissions remain open. No dynamic hindcast,
wave run, flood extent, pavement claim or operational notification claim is
promoted.

## ENG-009 handoff

ENG-009 may consume the four compact JSON products for isolated research review
and adapter-contract testing. Preserve native NAVD88, provisional status,
unknown-versus-zero semantics, event provenance and the 403 data-release gate.
Production use remains prohibited.
