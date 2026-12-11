# SacoCast 12-hour campaign resume

Last checkpoint: WP1 Unified Coastal Outlook validated on the cumulative branch.
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Begin WP2 by validating the recovered USGS OGC Cornish source contract and
adding deterministic fixtures for pagination, station datum, provisional
records, empty/stale/invalid/duplicate pages and explicit no-estuary-inference
behavior. Then implement the smallest bounded river-context adapter over the
existing source architecture. Preserve the independent publication and all
existing dashboard routes; do not turn discharge or stage into a coastal flood
depth, Camp Ellis total-water estimate or unsupported risk score.

WP1 implementation commit: pending push checkpoint after this state update.
The preceding integration commit was `2b756126f16bed88075346f1923e5d5ea6`.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
