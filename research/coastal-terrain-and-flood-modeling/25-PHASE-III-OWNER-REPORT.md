# SacoCast Coastal Terrain and Flood Intelligence
# Phase III Owner Report: Saco Pilot 01

## Executive result

Phase III advanced the Pilot 01 research package from Phase II static terrain analysis to an independently reviewed geographic domain, source-separated connectivity audit, vertical-datum evidence record and a deterministic numerical benchmark. The work did not produce an operational forecast, a calibrated dynamic hindcast or a property-specific prediction.

The most important finding is a coverage limitation that must remain visible in all future engineering work. The analytical computational domain is 113.581003 km², while the recovered native 1 m terrain collar covers only 7.338408 km², or 6.461% of that domain. The collar fully covers the land exposure area and overlaps 98.878% of the provisional primary land-and-water polygon, but that overlap does not establish continuous offshore or seabed coverage.

## A. Geography

Three products now exist:

- `saco-pilot-01-land-exposure-area.geojson`, 0.629685 km².
- `saco-pilot-01-primary-aoi.geojson`, 2.446639 km², including a provisional water portion of 1.816954 km².
- `saco-pilot-01-computational-domain.geojson`, 113.581003 km².

The land polygon preserves the Phase II land-oriented geometry. The expanded primary AOI and computational domain are explicitly labeled provisional because the current Atlantic water construction uses an offset approximation and the river portion uses a buffer rather than a surveyed two-bank waterbody polygon. This is a documented research improvement, not a release-qualified hydrodynamic boundary.

## B. Terrain and bathymetry

Actual source products remain available and checksum-tracked: the USGS 2020 1 m DEM, four NOAA 2022-2023 topobathymetric tiles, NOAA/USACE 2014 context tiles, Maine Geological Survey nearshore point extracts, and two NOAA BAG regional products. The BAG footprints do not intersect Pilot 01. MGS contributes actual Camp Ellis points, but not a continuous local seabed surface.

The native terrain collar contains 7,338,408 valid 1 m cells in EPSG:26919. The land terrain is suitable for static research within its footprint. A seamless land-to-seabed dynamic model is not yet scientifically qualified.

## C. Vertical datums

The USGS Camp Ellis series uses the published parameter label `Feet above NAVD88, radar`, but the recovered evidence does not establish the radar sensor zero as a direct surveyed NAVD88 tie. NOAA Camp Ellis tidal metadata and a VDatum cross-check provide context and uncertainty, not permission to force a conversion. Portland thresholds remain Portland MLLW thresholds only. They must not be applied directly to NAVD88 terrain.

## D. Road exposure

The native road analysis contains 81 segments across 30 named roads and 7,206 m of centerlines. It generated 145 georeferenced terrain-minimum candidates. These remain candidates, not verified road depressions. The current data do not provide enough road-crown, curb, drainage or access-path evidence to label a closure, ponding duration or safe-passage threshold.

## E. Static connectivity

The independent review reproduces 5,011 connected land cells at 0 ft NAVD88, 29,492 at 4 ft, 71,391 at 5 ft and 117,261 at 7 ft. The large four-to-five-foot transition is algorithmically real in the current terrain and masks, but it is a distributed set of low-saddle and pathway transitions rather than a proven single breach. Ocean and river outputs converge at 2 ft and above because the same traversable terrain component becomes reachable from both seed families. That is not source causation.

All 15 six-inch scenarios are monotone. The separate review, CSV, transition GeoJSON and scenario rasters preserve the result. Existing 1, 5, 10 and 20 m sensitivity products show that reported area is resolution-dependent.

## F. Historical reconstruction

The UNE Phase II branch provides actual January 10 and January 13 station and offshore wave evidence. The reported Portland peaks are 13.834 ft and 14.572 ft MLLW, while Camp Ellis reports 8.53 ft and 9.43 ft in its published radar reference. The listed offshore significant wave-height maxima are 6.982 m and 6.640 m. No valid Pilot 01 dynamic hindcast is claimed because local bathymetry, datum tie and georeferenced impact evidence remain incomplete.

## G. Dynamic modeling

SFINCS remains the preferred first candidate for future bounded dynamic research, with a separate wave-model workflow such as SWAN when local bathymetry and validation data are available. Phase III produced a synthetic wetting/drying benchmark with passed still-water, barrier/saddle and stage-monotonicity cases. It also produced a bounded 20 m actual-geography prescribed-stage smoke experiment using Pilot 01 terrain and masks. Both are research tests, not a Saco hydrodynamic model. No calibrated forecast or historical hindcast was completed.

## H. Prototype and engineering

The isolated browser prototype and actual Phase II derived products remain preserved. The Phase III handoff adds nested domain products, evidence registers, scientific qualification, uncertainty budget, publication contract, numerical benchmark, resume instructions and corrected connectivity metadata. The available environment did not provide a Chromium executable for live browser smoke testing, so no browser pass is claimed here.

## I. Readiness

Static connectivity is M5 actual-data research with M6 software tests. AOI geometry is M4/M5 because the water portion is provisional. The Camp Ellis datum transformation is M2 research. The dynamic model is M4 synthetic benchmark only. Historical Pilot 01 hindcast is M2/M3 blocked. Production integration remains M0 by design.

## J. Exact next assignment

Acquire authoritative waterbody polygons and both-bank river geometry, qualify a continuous local bathymetric surface, resolve the Camp Ellis reference, and build explicit terrain and bathymetry coverage masks. Then run a bounded actual-data dynamic smoke test with hypothetical local NAVD88 forcing only. Preserve a separate calibration event and independent validation event before any operational interpretation.

No production deployment, production data modification, notification, schedule change or application-branch merge occurred in this phase.
