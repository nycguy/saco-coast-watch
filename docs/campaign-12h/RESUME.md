# SacoCast 12-hour campaign resume

Last checkpoint: WP2 Saco River context validated on the cumulative branch.
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Begin WP3 by inventorying retained `data/coastal-history.json`, historical
event records and the recovered next-generation research dossiers. First add
deterministic fixtures for evidence role, source hash, date/window,
completeness, geographic scope, search, empty and malformed records. Then
implement the smallest sourced historical-storm index/comparison reader while
preserving the existing event history and fixed-window semantics. Keep observed
outcomes, archived forecasts, model reconstructions and anecdotal reports
separate; do not invent impacts or reconstruct missing observations.

WP2 implementation commit: pending push checkpoint after this state update.
The preceding WP1 implementation commit was `8662d1e9ec4ef33171b8528d56e8137aea84b8d3`.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
