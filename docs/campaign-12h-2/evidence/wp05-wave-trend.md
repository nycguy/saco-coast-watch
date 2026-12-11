# WP05 evidence — bounded native wave trend

The existing NWS GYX/70,49 parser already preserves native coastal-grid wave-height and period intervals and explicitly reports unsupported directional and partition fields. Campaign II adds `endpoint_change`: a first-to-last comparison over the native intervals actually present in a lane.

The display reports endpoint change as `rising`, `falling`, or `steady` only when at least two valid intervals exist. Height uses a 0.05 m display tolerance, period uses 0.5 s, and direction is range/unit validated if the source supplies that lane. Fewer than two intervals yields `insufficient_sample`; no smoothing, interpolation, extrapolation, beach transformation, runup, setup, energy-period substitution, or impact score is calculated. Stale guidance is withheld from the optional display. The UI states the sample count and leaves unsupported fields unavailable.

Focused evidence: 17 wave/parser and frontend-architecture tests passed, Python compilation passed, and `node --check js/coastal-intelligence.js` passed. The implementation remains M4 because this branch does not claim a continuous published wave-grid capture or operational verification cohort.
