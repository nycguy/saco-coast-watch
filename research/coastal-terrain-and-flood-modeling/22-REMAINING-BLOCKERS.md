# Remaining blockers

1. Local vertical datum reconciliation between NAVD88, Portland MLLW, MLLW BAG
   surfaces and Camp Ellis native gage height.
2. Complete authoritative 2022 South Central Maine terrain acquisition and
   tile-level acquisition-date index for all primary neighborhoods.
3. Permissioned acquisition and reuse review for UNE pre/post January 2024
   DEMs and orthomosaics.
4. Georeferenced municipal road-closure, high-water-mark and damage evidence.
5. Authoritative stormwater, culvert, tide-gate, seawall, bridge and dune
   crest inventory.
6. Independent terrain-resolution, barrier, seed-mask and vertical-uncertainty
   sensitivity analysis. Phase II has a first 1/5/10/20 m sensitivity case,
   but it is not a full error analysis.
7. Multi-event dynamic model calibration and out-of-sample validation.
8. Compact vector/raster publication design and browser smoke tests. The
   isolated Pilot 01 viewer now exists, but Chromium was unavailable for live
   viewport testing.
9. Cross-check Pilot 01 shoreline selection against current 3DHP waterbody
   and NOAA ENC harbor coastline/breakwater features.
10. Acquire and qualify actual Saco mouth jetty/breakwater geometry; the ENC
    service query was not successfully transferred in this execution.
11. Replace provisional offshore translation and river buffer with authoritative
   waterbody polygons, both-bank channel geometry and explicit forcing boundaries.
12. Acquire a continuous local bathymetric surface that intersects Pilot 01;
   the existing BAG files do not.
13. The Camp Ellis radar record needs a direct documented sensor-reference tie
   before it can force a terrain model as a calibrated local water surface.
14. Complete a georeferenced Pilot 01 impact library for January 2024 and at
   least one independent validation event.
15. Install and validate an actual dynamic model environment. The current
   synthetic benchmark is not a SFINCS or other hydrodynamic execution.
