# Dynamic model comparison

## Recommendation

Use a staged architecture:

1. Static terrain/connectivity first.
2. SFINCS for the first regional compound-flood prototype.
3. XBeach with SWAN for targeted wave setup, overwash and dune studies.
4. HEC-RAS 2D for detailed estuary, culvert, bridge and drainage validation.
5. ADCIRC or Delft3D FM only for later high-fidelity basin research.

## Comparative conclusions

| Framework | Best use | Main limitation for first release |
|---|---|---|
| SFINCS | Fast compound coastal/river/rainfall scenario ensembles | Requires compatible terrain, forcing and calibration; does not replace wave-runup physics. |
| XBeach | Nearshore waves, setup, overwash, dune erosion and breaching | High-resolution hotspot model; not the first regional road-access engine. |
| SWAN | Spectral wave transformation and boundary forcing | Wave model, not a flood model. |
| HEC-RAS 2D | Channels, floodplains, structures, bridges and local hydraulics | Windows-first workflow and detailed input requirements. |
| Delft3D FM | Coupled hydrodynamics, waves and morphology | High setup and computational burden. |
| ADCIRC | Basin-scale surge and flexible unstructured meshes | Complex mesh/boundary/calibration and licensing review. |
| GeoClaw | Large-domain geophysical-flow comparison | Research-oriented setup; not a local road model. |
| LISFLOOD-FP | Efficient raster propagation and cross-checks | Version/licensing fragmentation and less coastal specialization. |

The zero-recurring-cost architecture is compatible with precomputed scenario
ensembles on local or already available execution resources. It is not
compatible with unbounded browser-side dynamic modeling or continuous
high-resolution operational runs without additional compute and validation.
