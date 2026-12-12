# Phase III Codex Handoff

## Completed in this checkpoint

- Recovered and preserved Phase II native terrain, scenario, road and source products.
- Created separate land exposure, primary land-and-water and computational-domain products.
- Quantified the coverage defect: 7.338408 km² native 1 m collar versus 113.581003 km² analytical computational extent.
- Independently reproduced native connectivity counts, monotonicity and source convergence.
- Corrected component bounding-box calculation in the independent review script.
- Recorded the Camp Ellis datum conclusion: preserve the reported NAVD88 radar reference, but do not claim a direct sensor-zero tie.
- Added a deterministic synthetic wetting/drying benchmark.
- Added a bounded 20 m actual-geography prescribed-stage smoke experiment with a maximum-depth GeoTIFF and monotonicity/NoData checks.
- Added Phase III evidence, qualification, uncertainty and handoff records.

## Highest-value next engineering assignment

Acquire and qualify a true authoritative waterbody and both-bank Saco River geometry, then acquire a continuous local nearshore and estuarine bathymetric surface with a documented vertical datum. Build terrain and bathymetry coverage masks before any dynamic model run.

## Do not implement yet

- Portland MLLW thresholds directly on NAVD88 terrain.
- Camp Ellis-to-terrain conversion without direct datum evidence.
- A Saco Bay dynamic hindcast using the non-overlapping BAG files.
- Ocean-versus-river causal labels from static connectivity convergence.
- Road closure, property flooding, ponding duration or safe-passage claims from terrain minima.

## Reproduction commands

```bash
cd research/coastal-terrain-and-flood-modeling
python scripts/build_phase3_domains.py
python scripts/independent_connectivity_review.py
python scripts/run_numerical_benchmark.py
python scripts/run_geographic_stage_experiment.py
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py'
```

The last command is the supported test invocation in the current lightweight environment. A direct repository-root invocation requires `PYTHONPATH` or an equivalent package configuration.
