> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Competitive Research — Partial Evidence

Government products win on authority and transparent applicability; SacoCast should win on cross-source coastal interpretation and fixed-window changes. NOAA inundation dashboards offer station context, NWS Gray supplies local official forecasts, NDBC provides observations, NERACOOS/WebCOOS provides regional sensing/imagery, Digital Coast offers planning layers. Surf and tide applications compete on fast mobile task completion, but their proprietary local wave transformations cannot be assumed reproducible or freely redistributable.

Retrieved NWS coastal-waters text contains Wave Detail with directional components, heights and periods for some periods/zones. This offers a lower-complexity first forecast integration than operating a nearshore model. Preserve zone and time intervals and missing-detail periods. It does not establish exact beach surf.

Shortlist to examine before dependency adoption: Leaflet (already vendored, BSD-2-Clause); xarray/netCDF4 for offline grid inspection (licenses/version/dependency review still required); SWAN for spectral nearshore transformations; ADCIRC/SCHISM/Delft3D for tide/estuary and wave coupling; GeoClaw for suitable inundation research; NOAA VDatum for local vertical reference transformations. No new dependency selected or executed here. These model names are candidates, not endorsements or proven zero-cost operational solutions.

Open-source repository maintenance, exact licenses, pinned revisions, benchmark comparisons and representative commercial surf/marine/tide UX still require direct investigation. Do not claim a comprehensive competitive review from this checkpoint.
