# SacoCast 12-hour campaign resume

Last checkpoint: campaign initialization from Sprint 2A.  
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Integrate local implementation commit
`2fc5cb587e624c1b00434dbb01b06399e21f5493` onto this cumulative branch using a
conflict-aware merge. Preserve Sprint 2A location profiles, registry, ANZ154
marine adapter and its tests. Resolve overlapping `index.html`, `js/app.js`,
`js/config.js`, publication/artifact plumbing and documentation deliberately.
Run the complete local suite and the coastal-intelligence smoke at 390px and
1440px. Update `CAMPAIGN-STATE.json`, commit and push the integration package.

## After integration

Begin WP1: implement a display-only Unified Coastal Outlook using native source
intervals and the existing coastal impact timeline. Preserve the classic chart,
table, CSV and existing routes. Add tests for DST, gaps, conflicts, horizons,
stale/missing products and fixed 24/72-hour windows. Do not add a composite
risk score or production data source until its contract is validated.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
