# Phase III Resume

## Current checkpoint

The branch contains Phase III AOI/domain products, an independent connectivity review, datum evidence, terrain and bathymetry qualification, historical evidence status, a synthetic numerical benchmark and updated handoff records. No production files or application branches were changed.

It also contains a 20 m actual-geography prescribed-stage smoke experiment. Treat its output as a test harness, not as dynamic hydrodynamic prediction.

## Resume order

1. Inspect the latest terrain research branch and verify the Phase III checkpoint SHA.
2. Review `26-AOI-AND-DOMAIN-VALIDATION.md` and treat the water geometry as provisional.
3. Acquire authoritative waterbody polygons, both riverbanks, jetty/breakwater geometry and forcing boundaries.
4. Acquire continuous local bathymetry and resolve its vertical reference against the terrain.
5. Recover the UNE raw and derived archives by checksum, without duplicating the full acquisition.
6. Add georeferenced January 2024 evidence only when coordinates and timestamps are defensible.
7. Run the synthetic benchmark and the full unittest suite before changing the model kernel.
8. Build an actual-data bounded dynamic smoke test only after the coverage and datum gates pass.

## Current maturity

- AOI geometry: M4/M5 provisional.
- Native terrain and static connectivity: M5 actual-data research, M6 software-tested.
- Road low points: M4/M5 candidates, not verified depressions.
- Camp Ellis datum transformation: M2 research, unresolved.
- Dynamic model: M4 synthetic benchmark only.
- Historical Pilot 01 hindcast: M2/M3 blocked.
- Production integration: M0 and intentionally out of scope.

## Safety boundary

Do not modify `main`, Campaign IV, the UNE research branch, production hosting, Workers, D1, schedules, subscribers or notifications. Do not claim live deployment or operational property-specific prediction.
