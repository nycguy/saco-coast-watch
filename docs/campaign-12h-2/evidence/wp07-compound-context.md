# WP07 evidence — compound-flooding context gate

`scripts/compound_flooding_analysis.py` matches coastal water observations in feet MLLW to USGS Cornish discharge observations in native cubic feet per second using a bounded time tolerance. It rejects incompatible units, malformed or distant timestamps, and withholds association metrics below the configured minimum pair count. The default result is therefore `insufficient_sample` unless a future durable publication supplies enough compatible pairs.

This is a coverage and quality gate, not a hydrodynamic model. Cornish is upstream, coastal levels are measured elsewhere, and even a qualified correlation would not establish causation, estuary backwater, compound flood depth, runup, or property impact. No real matched cohort is claimed in this checkpoint. Focused river/compound tests passed, including weak-sample, unit, and time-tolerance cases.
