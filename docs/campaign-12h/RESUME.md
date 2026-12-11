# SacoCast 12-hour campaign resume

Last checkpoint: WP3 Historical Coastal Storm Library validated on the cumulative branch.
Branch: `implementation/sacocast-12h-campaign`  
Baseline: `4919a3a3ba717180393fc8bb52fe6a90dc0936e0`

## Exact next executable task

Begin WP4 by inspecting the existing forecast capture and durable-history
architecture plus the recovered S2B forecast-run design. First add
deterministic fixtures for missing issuance, station/datum identity, valid
horizons, duplicates, late or retrospective captures, raw hashes and byte
caps. Then implement archive-health metadata only; preserve nominal cycle,
actual issue/publication, first capture, valid times, raw hash and capture
kind. Do not produce forecast-accuracy scores or treat retrospective captures
as operational cohorts.

WP3 implementation commit: pending push checkpoint after this state update.
The preceding WP2 implementation commit was `de63b4997bfde18a9c3b3c00817737bf51994063`.

## Recovery rules

Never reset or rewrite the branch, delete evidence, merge to main or deploy
production. If blocked, record the blocker and select the next feasible backlog
item. Every package ends with a pushed checkpoint and a new exact next task.
