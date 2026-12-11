> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Flood Mapping and Compound Flooding

Current alert polygons are official warning coverage, not inundation. FEMA NFHL is regulatory probability/hazard information, not today's expected extent. Historical documented extent is an observation/report layer with event/source uncertainty. NOAA sea-level scenarios are potential planning scenarios, not an event forecast. Each requires separate legend and toggle; do not use identical fills without semantics.

FEMA service metadata retrieval is recorded; no exact Saco Bay official forecast inundation extent has been verified. Needed investigation: NHC potential storm-surge coverage limits and activation, NWS/NWC coastal products, USGS coastal change probabilities, NOAA Digital Coast metadata, Maine flood/erosion layers, municipal roads and access. No terrain flood map prototype is offered because defensible source layers and datum transformations are not yet validated.

Bathtub methods omit connectivity, drainage, friction, structures, overtopping and hydrodynamics. They may only be considered explicitly labeled planning scenarios with scientific review, never local forecast impacts. Portland gauge levels cannot be transferred onto Saco terrain without demonstrated spatial water-surface validity. MLLW-to-NAVD88 requires location-specific authorized transformation with uncertainty, epoch and coverage checks; never use a single guessed offset.

River tier 1: display verified upstream USGS station metadata, measured discharge/stage and timestamps with upstream label. Tested legacy service failed 503; new OGC endpoint returned older estimated values because query omitted time bounds. Follow-up bounded acquisition and station metadata succeeded:01066000 is Saco River at Cornish, Maine. Tier1 is conditionally feasible; repeated freshness, pagination, qualifier and stage-datum handling remain acceptance gates.

Tier 2: display coincident elevated upstream flow and coastal guidance, not causal/quantitative flood depth. Must first examine travel times, regulation and tidal influences and historical coincident events. Tier 3: quantitative compound flood forecast needs estuary model, river boundary conditions, tides/surge/waves, bathymetry, structures and local water-level calibration. None demonstrated here. Require monitoring at the mouth and independent event validation, with local experts, before quantitative product claims.

## Targeted Follow-Up

See [15-Targeted-Findings.md](15-Targeted-Findings.md) for successful bounded river acquisition, actual NWS wave grid variables and spectral consistency tests. Earlier failed/unbounded requests remain evidence; they do not negate the follow-up success. These findings refine, but do not complete, the scientific acceptance gates.
