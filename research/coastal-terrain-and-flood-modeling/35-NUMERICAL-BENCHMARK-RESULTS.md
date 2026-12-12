# Phase III Numerical Benchmark Results

## Execution

`scripts/run_numerical_benchmark.py` completed three deterministic synthetic cases. The output is `processed/numerical-benchmark/numerical-benchmark-results.json`.

| Case | Result |
|---|---|
| Still-water equilibrium | Passed, 20 of 20 cells reached |
| Barrier and saddle | Passed, 0 interior cells below the saddle and 17 at the saddle stage |
| Prescribed-stage monotonicity | Passed, wet-cell counts 4, 15, 18 and 20 |

The benchmark uses a four-neighbor reachable wet/dry kernel with a prescribed water-surface stage. It is a known-answer regression fixture for barriers, saddles and monotonicity.

## Scientific interpretation

The benchmark demonstrates deterministic behavior of the research kernel only. It is not a numerical coastal hydrodynamic model, does not conserve transported volume, and does not include velocity, momentum, friction, wave forcing, rainfall, infiltration, drainage or river discharge. It is therefore M4 fixture maturity, not M5 geographic model maturity.
