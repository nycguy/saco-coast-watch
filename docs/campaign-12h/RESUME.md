# SacoCast 12-hour campaign resume

Last checkpoint: coastal-intelligence integration validated on the cumulative branch.  
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Begin WP1 by inspecting the existing `impactTimelinePanel`, `hazards.js`,
`briefing.js`, `coastal-intelligence.js` and fixed-window tests. First add
deterministic native-time interval tests covering DST, gaps, conflicts,
horizons, stale/missing products and fixed 24/72-hour windows. Then implement
the smallest display-only Unified Coastal Outlook reader over existing source
snapshots. Preserve the classic chart, table, CSV, location/marine panels and
all S2A/coastal-intelligence routes. Do not add a composite risk score or
production data source.

Integration commit: `2b756126f16bed88075346b6fa96f1923e5d5ea6`.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
