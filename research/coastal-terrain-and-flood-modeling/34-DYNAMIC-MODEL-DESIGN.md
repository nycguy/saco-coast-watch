# Phase III Dynamic Coastal Model Design

## Selection

SFINCS remains the preferred first candidate for bounded coastal inundation research because its structured-grid approach is a plausible fit for precomputed terrain scenarios and zero-recurring-cost research execution. It is not selected as an operational model in this phase. SWAN or another wave model may be required for nearshore wave transformation, while XBeach is more appropriate for event-scale beach and dune response questions. HEC-RAS 2D remains a useful comparison for river and drainage hydraulics but introduces different terrain, mesh and licensing workflows. Delft3D, ADCIRC and GeoClaw are credible research frameworks but are heavier than required for the initial pilot objective.

The current official references reviewed were the [Deltares SFINCS repository](https://github.com/Deltares/SFINCS), [SFINCS documentation](https://sfincs.readthedocs.io/en/latest/), [SWAN project site](https://swanmodel.sourceforge.io/home.htm), and [XBeach documentation](https://xbeach.readthedocs.io/en/latest/). SFINCS source and documentation are available without a monetary software fee through the cited public pathways; the exact license text remains authoritative for redistribution. SWAN is distributed under GPL terms. Availability does not remove the need for qualified inputs and independent validation.

## Actual status

The branch contains an executable synthetic wetting/drying benchmark and a bounded 20 m actual-geography prescribed-stage smoke experiment, not a Saco Bay SFINCS run. The benchmark verifies still-water behavior, a barrier and saddle transition, and monotonic response to a prescribed stage ramp. The geographic smoke test verifies recovered Pilot 01 terrain and masks without wetting NoData. Both intentionally omit momentum, friction, wave setup, overtopping, drainage, river discharge and mass-conserving volume transport.

The actual-geography model is blocked from scientific execution by the combination of incomplete local bathymetry, incomplete computational-domain terrain coverage, unresolved Camp Ellis sensor datum tie, and missing georeferenced event observations. These blockers are documented rather than filled with invented forcing.

## Proposed model architecture

1. Build a qualified land-to-seabed grid with explicit NAVD88 or another documented vertical reference.
2. Run SFINCS with separate ocean and river boundary forcing and explicit wetting/drying.
3. Use a separate wave transformation workflow, initially SWAN or a justified reduced-order method, to estimate nearshore wave conditions. Do not add offshore significant wave height directly to the water level.
4. Represent culverts, tide gates, seawalls and dune gaps as evidence-backed alternatives, not default impermeable barriers.
5. Calibrate only against independent, time-stamped observations and validate on events not used for calibration.

## Release gate

No dynamic Saco Pilot 01 output should be called a forecast, hindcast or validated flood map until the input domain, vertical references, forcing, model behavior and independent geographic evidence meet explicit acceptance criteria.
