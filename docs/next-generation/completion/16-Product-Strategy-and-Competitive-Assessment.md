# Product Strategy and Competitive Assessment

SacoCast is a coastal decision aid: present conditions, next windows, fixed 24-hour changes, and geographic applicability. A summer visitor needs tide, regional sea state and official beach guidance; an exposed homeowner needs official warnings, water guidance and evidence of uncertainty. Neither needs a generic card wall duplicating an airport weather application.

## Comparison and selected lessons

| Product family | Verified advantage / source | SacoCast decision |
|---|---|---|
| NOAA CO-OPS | Station identity, tide/observed separation, datum metadata, retrospective six-minute data acquired | Preserve authority and timing; add local applicability explanation rather than relabel regional levels |
| NWS Gray RR9 and CWF | Local official total-water point and regional Wave Detail text acquired | Integrate exact products into separate lanes; no component invention |
| NWPS | Gauge metadata, datum, impacts, historic crests and forecast validity acquired | Link authoritative hydrograph; display actual availability rather than descriptive forecast claims |
| NERACOOS | Correct ERDDAP index acquired, regional observations and nomogram context | Use as complementary research source; verify dataset units/license before adoption; nomogram not a universal flood model |
| Maine Geological Survey | Historical HWL/vegetation/wall shoreline curves acquired | Separate historical morphology from forecast inundation; no erosion-rate extrapolation |
| NOAA Digital Coast / 3DEP | Planning terrain/scenario resources and actual 1m DEM metadata | Research/planning context only until datums, connectivity and calibration validated |
| Surf, tide and marine commercial applications | Common user tasks: quick spot selection, swell components, readable tide curves | Borrow task grouping only. No proprietary forecast scraping, claimed benchmark, copied design or assumed redistribution rights |

Commercial product live usability and proprietary methodology were not independently audited; those are excluded from evidence-based scientific conclusions. They are not prerequisites for exposing currently hidden SacoCast data.

## Library assessment

GitHub metadata snapshots show recent pushes and non-archived status for xarray (Apache-2.0), netcdf4-python (MIT), SCHISM (Apache-2.0), GeoClaw (BSD-3-Clause), NOAA inundation-mapping (Apache-2.0). Delft3D metadata reports NOASSERTION, requiring actual component-license review. A recent push is not a maintenance quality assessment. These are candidate tools, not adopted dependencies. Exact executable revisions/dependency trees must be reviewed before installation. Existing Leaflet remains sufficient for map layers; no replacement library selected. Standard-library research readers demonstrate that metadata/point subsets do not inherently require a new data stack.

## SacoCast and EastCast boundaries

Keep EastCast at /eastcast/ as a regional companion. Its radar, regional warning map, marine/rain/wind modes, point inspector, state narratives, horizon controls, share, regional radar GIFs and locate action have distinct scope. A main-navigation companion link is sufficient. Do not pull regional radar/tile requests into SacoCast initial load. Share only time/provenance/alert adapters behind fixtures; keep release and source contracts testable without introducing a shared runtime service. Preserve both URLs and existing branding. Remove neither app's useful controls merely because source data overlap.

## Consolidation decisions

Replace full-page SacoCast reload with throttled data refresh; retain hard reload via browser and explicit recovery fallback. Consolidate threshold copy in one accessible explainer while keeping Portland/datum labels beside values. Relocate January 2024 comparisons to sourced history with contextual links. Preserve table/calendar/chart: they serve distinct accessibility/horizon tasks. Airport threshold subscriptions remain compatible; move them into optional Advanced preferences. No existing subscribed category is deleted from a guess about usage. Decorative motion may be removed where it conveys no additional condition, retaining a static icon and text. No broad feature deletion is approved.
