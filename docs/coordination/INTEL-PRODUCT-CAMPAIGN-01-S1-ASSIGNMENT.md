# INTEL-PRODUCT-CAMPAIGN-01-S1
## 14-hour Signal Board development segment

Parent campaign: INTEL-PRODUCT-CAMPAIGN-01  
Requested by owner: 2026-12-26 ET  
Status: owner-requested; ready for independent scope review and native Codex admission; not dispatched by this record  
Execution budget: up to 14 hours of eligible active engineering execution  
Production effect: none

## Objective

Build and validate the first nonproduction Signal Board candidate in SacoCast's existing application code path. This is a real development segment, not a documentation-only exercise. It must turn existing observations, forecasts, alerts and captured summaries into accurate, plain-language coastal decision support while preserving scientific distinctions and existing functionality.

Target branch: `implementation/coastal-intelligence-product-campaign-1`  
Required isolation: dedicated worktree; no reset or overwrite of unrelated work.

## Baseline and authority

Before editing, recover the current `main` and `ops/project-coordination` heads, current `PROJECT_STATE.json`, project register, software-development approach, production source, tests, workflows and deployment structure. Record exact commit and relevant file hashes. Stop if the baseline, writer ownership or branch state is ambiguous.

## Permitted scope

- Existing frontend production code, data/intelligence/briefing/hazard contracts, styles, tests and fixtures.
- New narrowly scoped Signal Board modules and deterministic helpers.
- Test-only fixtures and coordination evidence.
- Existing official/free data paths, without adding production acquisition.

## Prohibited scope

No production/main changes, deployment, Worker/D1 changes, subscribers, VAPID, notifications, schedules, workflows, new spending, new data acquisition, private raw reports, property/road/closure/routing/safety UI, splashover/local-impact UI, Atlas/Ledger implementation, or full NG rewrite.

## Functional target

Produce a candidate board that can show, when supported by current data:

1. current coastal state and freshness;
2. a plain-language conclusion understandable to a non-scientist;
3. deterministic change versus the fixed prior 24-hour window;
4. next 24-hour and next 72-hour forecast windows;
5. primary drivers and their roles;
6. official alerts and links;
7. expandable evidence and clear paths to existing detail views.

The board must never turn missing, stale, malformed or conflicting data into an all-clear. Each claim must preserve the distinction among observation, astronomical prediction, model guidance, official forecast/alert, captured historical evidence and anecdotal evidence. Use explicit states such as Supported, Mixed Evidence, Limited Data and Unknown.

Use Portland gauge thresholds only as configured: Minor 12.0 ft MLLW, Moderate 13.0, Major 14.0. Do not reinterpret Portland levels as local Camp Ellis impacts. Preserve Camp Ellis source-native meaning and state buoy limitations.

Local Impact Evidence and historical splashover/overwash reporting remain outside this segment. The candidate may expose a clear future integration boundary, but must not invent local rules or evidence.

## Required verification

Add deterministic tests for normal, stale, missing, malformed, contradictory and last-known-good data. Test fixed 24-hour comparisons, 24/72-hour windows, threshold boundaries, timezone/DST behavior, source-role separation, official alerts, navigation and unsupported-local-impact rejection. Run the repository's relevant unit, integration, syntax, build and artifact checks. Verify the assembled deployment artifact, referenced assets and manifests, and perform desktop and iPhone/mobile browser smoke checks plus basic accessibility checks where the environment permits.

## Evidence package

Publish on the engineering branch:

- exact baseline and changed paths;
- implementation summary and claim/source trace;
- test commands and results, including skipped checks with reasons;
- assembled artifact and browser evidence;
- known limits, rollback notes and next-phase recommendation;
- durable checkpoint(s) so the segment can resume without repeating completed work.

An independent fresh-context reviewer must assess the result before any production consideration.

## Stop conditions

Stop and publish a bounded partial handoff if baseline or ownership is ambiguous, a production side effect appears, a claim cannot be supported, required checks fail without a safe fix, browser validation is unavailable, independent review cannot be obtained, or the execution window ends. Do not broaden scope to solve those blockers.

## Acceptance

The segment passes only when the isolated candidate is traceable to authoritative existing data contracts, preserves current behavior, handles edge cases honestly, closes the assembled artifact, and has independent evidence for desktop/mobile functional usefulness. A partial implementation must be labeled partial and leave the exact checkpoint and next action.
