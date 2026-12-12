# Phase III Uncertainty Budget

| Component | Current evidence | Treatment | Release implication |
|---|---|---|---|
| USGS/NOAA terrain | Source metadata and native rasters | Preserve source code and survey identity; do not collapse into one accuracy value | Static research only |
| Terrain vertical accuracy | Source-dependent; Phase II placeholders include 0.15 m and 0.298 m for sensitivity only | Label placeholders as sensitivity cases, not certified accuracy | No formal confidence interval yet |
| Bathymetry | MGS points and non-overlapping NOAA BAG context | Do not interpolate unsupported seabed | Dynamic model blocked |
| Vertical datum | NAVD88 terrain; Portland MLLW; Camp Ellis reported NAVD88 radar label without direct sensor tie | Keep native references and explicit hypothetical NAVD88 scenarios | No direct gauge-to-terrain operational mapping |
| Horizontal geometry | EPSG:26919 source geometry and provisional water construction | Preserve geometry source and provisional label | AOI M4/M5 |
| Survey date | 2020 USGS, 2022-2023 NOAA and other source periods | Record acquisition dates; do not attribute differences to one storm | Change analysis not event attribution |
| Connectivity | 4-neighbor native grid and source masks | Sensitivity at 1, 5, 10 and 20 m; source convergence warning | Static threshold, not causation |
| Resolution | Connected area rises as grid coarsens in stored sensitivity results | Report resolution with every area | No scale-free area claim |
| Infrastructure | Culvert, drain, tide-gate, seawall and crest data incomplete | Run explicit alternatives when data are acquired; do not invent geometry | Dynamic pathways unresolved |
| Historical evidence | Station data strong; Pilot 01 georeferenced impacts sparse | Record evidence class and spatial precision | No independent geographic validation |

## Sensitivity evidence

At 1 m, the stored sensitivity results report 21,584 m² connected at the 1 m NAVD88 test level, compared with 22,700 m² at 5 m, 24,200 m² at 10 m and 27,600 m² at 20 m. The independent review confirms that resolution changes the magnitude of the result. The four-to-five-foot transition persists under alternate connectivity assumptions, but its area depends strongly on resolution.

The uncertainty budget is qualitative and evidence-linked. It is not a probability distribution and should not be rendered as a confidence percentage.
