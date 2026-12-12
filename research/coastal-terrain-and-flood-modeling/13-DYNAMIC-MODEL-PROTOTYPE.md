# Dynamic model prototype

No scientifically valid real-data dynamic Saco Bay run was claimed in this
checkpoint. The terrain and static-connectivity prototype is the prerequisite
fixture for a future SFINCS experiment.

## Required real-data inputs

- Datum-reconciled NAVD88 terrain and nearshore bathymetry.
- Explicit open/coastal boundaries and tidal water-level forcing.
- Compatible Camp Ellis/Portland/nearshore observations.
- River inflow and rainfall where compound flooding is represented.
- Roughness, channels, structures and drainage assumptions.
- Multiple historical events for calibration and out-of-sample validation.

## Proposed bounded experiment

Use a small Camp Ellis/Saco River mouth domain at 10–20 m computational
resolution with precomputed local NAVD88 water-surface scenarios. Compare
SFINCS results against the static minimax threshold, then against an HEC-RAS
or equivalent site-scale domain where structure data exist. Keep wave forcing
separate until SWAN/XBeach data are available.

The resulting maturity would remain M4/M5 experimental until independent
historical agreement is demonstrated.
