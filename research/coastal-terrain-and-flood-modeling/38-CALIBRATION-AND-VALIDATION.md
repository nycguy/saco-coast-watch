# Phase III Calibration and Validation

## Current status

No dynamic calibration or independent validation is claimed. Static connectivity has deterministic regression tests and actual terrain inputs, but it has not been validated against a georeferenced flood boundary.

## Proposed separation

- Calibration event: fit only defensible roughness, boundary-transfer or structure assumptions using observations that are not reused as validation evidence.
- Validation event: evaluate a separate storm with withheld observations.
- Leave-one-event-out: repeat across multiple events when the evidence library supports it.

## Acceptance measures

Future model review should report water-level peak error, peak timing error, observed-versus-modeled high-water-mark difference, inundation intersection-over-union where a mapped boundary exists, flood-arrival timing error, recession timing error, and road-exposure timing error. Every metric needs evidence count and spatial precision.

## Current scientific gate

The branch cannot pass the validation gate because the Pilot 01 impact library is incomplete, the local forcing datum is unresolved, and the model domain is not fully covered. A successful numerical execution would not change that status.
