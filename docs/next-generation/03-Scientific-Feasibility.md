> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Scientific Feasibility and Acceptance Gates

## Established boundaries

Portland station 8418150 is regional context, not Saco Bay local flood depth. Minor 12.0, Moderate 13.0, Major 14.0 ft MLLW remain unchanged. Astronomical tide excludes meteorological residual and waves. Observed-minus-predicted water level is a residual, not a uniquely identified storm-surge component. Camp Ellis RR9 is official combined total-water guidance and must not be disaggregated or added to waves. Source text explicitly excludes long-period swell events.

## Wave methods

Significant wave height is statistical offshore sea state, not the highest wave or breaking height. Deep-water flux P = rho*g²*Hs²*Te/(64*pi) in W/m requires energy period Te and deep-water validity. Dominant/peak period is not Te. The experiment intentionally returns no flux when only dominant period exists. Spectral energy-period calculation requires unit-aware frequency bins, valid density, missing-bin rules, and independent integration against reported spectral moments. Data files retrieved; spectral moment consistency experiment now matches 2,093 timestamp pairs with published buoy height (MAE 0.0309 m); independent instrument validation remains open. See 15-Targeted-Findings.

Wave steepness Hs/L0 uses L0=g*T²/(2*pi) under deep-water assumptions and a documented representative period. It is descriptive, not a rip-current or breaking-wave warning. Shoaling/refraction need bathymetry, depth, directional spectra and boundary conditions. Empirical Stockdon-style runup requires applicable sandy-beach morphology, measured slope, deep-water inputs and validation; a structure-dominated river mouth cannot be assumed within its applicability. No local runup calculation approved.

Onshore wind component = U*cos(theta_from - normal_seaward). Positive means flow toward land. Validate true-north directions, from/toward conventions, units, orientation smoothing and uncertainty. Unit tests cover onshore/alongshore/offshore, but no local normals have been validated. Do not enable numerical locality from hand-entered orientation estimates.

## Stages and independent evidence

A: display attributed observations and official zone/point guidance after stale/missing/type tests. B: qualitative coincident periods with explicit input coverage after comparison with existing high-water logic. C: local exposure descriptors only after authoritative shoreline geometry and expert review. D: wave transformation/runup only after multi-event local sensor or independently surveyed impact validation. E: inundation/compound models require terrain+bathymetry datum reconciliation, boundary forcing, structures, connectivity, calibration and independent holdout events. No stage inherits approval from successful endpoint retrieval.

No calibrated injury, property damage or flood probability is proposed. Application-derived attention labels must say they are not official warnings. A falling modeled water value alone cannot establish improving overall coastal conditions.

## Targeted Follow-Up

See [15-Targeted-Findings.md](15-Targeted-Findings.md) for successful bounded river acquisition, actual NWS wave grid variables and spectral consistency tests. Earlier failed/unbounded requests remain evidence; they do not negate the follow-up success. These findings refine, but do not complete, the scientific acceptance gates.
