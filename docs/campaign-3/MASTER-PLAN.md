# Coastal Intelligence Platform — Campaign III master plan

Campaign III advances the development-only Coastal Intelligence Platform while
preserving SacoCast production and the existing Campaign II evidence. The
working designation is not a public rename and has no production target.

## Operating contract

- Branch only from and push `implementation/coastal-platform-campaign-3`.
- `main`, SacoCast Pages, data-delivery, Worker/D1, subscribers, schedules,
  notifications, and the protected 72-hour acceptance cohort are read-only.
- Use free authoritative sources, bounded requests, immutable publication hashes,
  whole-publication LKG recovery, and explicit source failure states.
- Missing data is unavailable, not zero hazard. Observations, astronomical
  predictions, official forecasts, model guidance, derived departures, and
  narratives retain distinct roles.
- Portland 12/13/14 ft MLLW thresholds apply only to station 8418150.

## Work order and exit gates

1. WP00 recovery and governance — complete.
2. WP01 isolated product artifact and two-region foundation — complete at M6
   development evidence.
3. WP02 historical storm intelligence — in progress. Build bounded event
   libraries, source hashes, role-preserving charts, compatible comparison
   gates, and deterministic tests. Do not claim accuracy or comprehensive
   coverage from a small cohort.
4. WP03 wave intelligence — acquire NDBC/NERACOOS alternatives where allowed;
   preserve native directional/spectral/swell fields and fail closed when
   blocked.
5. WP04 GIS and beach context — expand authoritative layers and qualitative
   comparisons without exposure or transformation claims.
6. WP05 regional expansion — verify Saco Bay and New Hampshire, then add one
   additional region only if its source identity and thresholds are explicit.
7. WP06 river/estuary context — integrate bounded USGS records and lag-aware
   contextual comparisons; no compound prediction.
8. WP07 isolated preferences/cameras/resource controls — local behavior only,
   no production subscriber access.
9. WP08 integrated mobile/accessibility/reliability validation — six widths,
   artifact integrity, failure injection, screenshots, and hosted read-only
   validation if the workflow is safely isolated.
10. WP09 bounded Coast/Shore naming research and shortlist.
11. WP10 independent challenge review, maturity reconciliation, release
    readiness, and resume handoff.

Each completed package requires focused tests, scientific review, maturity and
evidence updates, an implementation commit, a separate campaign-state commit,
and a pushed development checkpoint. A passing test or commit is not a campaign
exit condition.

## Current queue

The active queue is WP02 historical storm acquisition and verification, followed
by WP03 alternative wave acquisition. The current durable evidence includes
four NOAA CO-OPS storm windows; NDBC historical files and USGS historical API
requests returned HTTP 403 in the managed environment and must not be replaced
with unrelated stations or fabricated values.
