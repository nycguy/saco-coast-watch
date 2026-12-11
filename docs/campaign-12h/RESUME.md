# SacoCast 12-hour campaign resume

Last checkpoint: WP6 Coastal Map Layer Contract and optional metadata disclosure validated on the cumulative branch.
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Begin WP7 by reviewing the existing notification, camera and location
preference contracts. Implement only additive, synthetic or local preference
improvements that preserve subscriber/device identity, sound behavior, origin
checks, delivery accounting and production schedules. Keep camera rights and
retention explicit. Test deduplication, expiry, quiet-hour/DST boundaries,
missing-source behavior and six-width mobile settings before any Worker or
subscriber migration is considered.

WP5 implementation commit: pending push checkpoint after this state update.
The preceding WP4 implementation commit was `324ac127`.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
