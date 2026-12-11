# SacoCast 12-hour campaign master plan

## Mission

Continue SacoCast from the verified Sprint 2A release candidate into a
scientifically defensible coastal decision-support application while preserving
the active production reliability acceptance cohort, immutable publication
architecture and $0 recurring-cost constraint.

## Baseline

- Cumulative baseline: `implementation/sacocast-s2a-location-marine`
- Baseline commit: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`
- Campaign branch: `implementation/sacocast-12h-campaign`
- Local unique candidate preserved: `170d81b918c4a57a91ff33d3c5136aa3048f742b`
- Local implementation package: `2fc5cb587e624c1b00434dbb01b06399e21f5493`

## Inherited packages

Sprint 1 discovery/clarity and Sprint 2A location/marine profiles are inherited
subject to the recorded validation evidence in `docs/sprint-1/` and
`docs/sprint-2a/`. The local source-aware coastal-intelligence package is an
independent validated package and must be integrated without discarding either
baseline.

## Sequential work packages

1. Integrate source-aware coastal intelligence, then implement the display-only
   Unified Coastal Outlook and coastal impact timeline.
2. Add bounded Saco River/Cornish monitoring context without predicting estuary
   or Camp Ellis conditions from upstream values.
3. Build a sourced historical coastal-storm library and fixed-window comparisons.
4. Add forecast archival and verification infrastructure without unsupported
   accuracy claims.
5. Expand geographic/wave intelligence, including Hampton Beach, only where
   source and model limitations are explicit.
6. Add validated coastal mapping and historical shoreline context.
7. Improve notifications, cameras and user preferences only within free-plan
   and rights/capacity gates.
8. Complete integrated mobile UI/UX, accessibility, performance and resilience.
9. Run independent challenge review, remediation and release qualification.

Each package requires deterministic tests, missing/stale/malformed/boundary
coverage, browser checks, artifact verification, screenshot review, a durable
checkpoint and a pushed commit. Blocked scientific features are documented and
the next feasible package proceeds.

## Non-negotiable boundaries

No fabricated observations, forecasts, historical records, geometry, exposure,
runup, inundation or beach-specific hazard scores. No production merge/deploy,
scheduler/Cloudflare/subscriber/monitoring changes or notifications during the
active acceptance cohort. Preserve SHA-256 validation, atomic activation,
whole-publication fallback, durable history and $0 recurring cost.
