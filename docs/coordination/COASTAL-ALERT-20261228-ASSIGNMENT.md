# SacoCast COASTAL-ALERT-20261228: warning prominence, wind completeness and tide consistency

Status: owner-requested; engineering not yet dispatched or accepted. Date: 2026-12-28. Repository: nycguy/saco-coast-watch. Baseline: resolve latest main HEAD at admission; do not use stale PROJECT_STATE.code_sha as HEAD. Target engineering branch: fix/coastal-alert-20261228 (create only after writer-lane and existing campaign checks). Coordination branch is documentation-only.

## Evidence and problem
Owner iPhone screenshot at 07:42 ET on December 28 shows automatic event focus 'Coastal Storm', 'High Impact · Approaching', NWS Coastal Flood Warning and Watch chips, Portland forecast peak 11.74 ft at 2:18 PM ET, NWS land forecast peak gust '--', buoy 44007 waves 3.0 ft/gust 29 mph, rain 2.8 in next 24h, and missing NWS surf forecast. Current warning ingestion is evidently present; do not label it a total ingestion failure. The text 'high impact local impact potential' is redundant. Screenshot alone does not prove the wind or watch handling is defective.

## Scope
1. Inspect current main, current architecture, deployed app and data, AGENTS.md, checkpoint, workflows and existing tests. Reconcile with active INTEL-010, INTEL-014 and engineering campaigns; do not duplicate their branch ownership or alter their pending gates. Establish source timestamps, geographical applicability, warning/watch validity intervals and product provenance. Verify against authoritative NWS/NOAA records, not news paraphrases.
2. Make an active geographically applicable NWS Coastal Flood Warning prominent and intelligible in event focus and mobile briefing. Show severity, official valid interval, source and sourced impacts, distinguishing warning from watch and other hazards. Preserve event aggregation, accessibility, and other active alerts. Never infer local flood depths or impacts from Portland gauge alone. Do not manufacture surge, wave, wind or rain values.
3. Trace land-forecast peak-gust pipeline from NWS source to feed, normalization, freshness, event selection and rendering. Determine whether '--' means missing gust field, stale/malformed source, no forecast gust, or code defect. Fix proven defects; otherwise explicitly communicate unavailable guidance, source/time and preserve graceful degradation. Keep buoy observed gust distinct from forecast gust.
4. Audit Portland 11.74 ft MLLW forecast time and datum against NOAA source, including whether it includes meteorological residual and whether it is comparable to 12/13/14 ft MLLW minor/moderate/major thresholds. An official coastal flood warning can coexist with a below-threshold Portland forecast because waves, local geometry and guidance differ. Do not override or contradict official warnings with a gauge-only rule. Display clear caveat and distinguish predictions, observations and official alerts.
5. Correct awkward event copy and review iPhone hierarchy for clear hazard, timing, implications and uncertainty. Do not expand to redesign or new data vendor.

## Acceptance
- Deterministic fixtures: warning+watch differing times, active warning, expired warning, neighboring-area warning, no warning, stale/missing/malformed alert, boundary timestamps; verify severity precedence and sourced copy.
- Wind: valid peak gust, source with no gust, malformed/stale gust, buoy observed gust distinct, and cross-component integration.
- Tide: 11.74 vs 12.0 boundary, 12.0/13.0/14.0 thresholds, datum mismatch, absent prediction, warning present with below-threshold gauge.
- Run bash scripts/validate-local.sh, relevant existing tests, assembled deployment artifact verification, desktop and iPhone Playwright smoke and accessible contrast/touch checks. Document commands/results, source fixtures, and exact SHA. Independent fresh-context reviewer required.
- Publish engineering evidence and owner report on assigned branch; deploy only after independent review and existing release authorization. Monitor GitHub Actions and verify live production UI, data endpoints and warning timing after approved deployment. No Worker/D1, subscriber, schedule, notification or paid API change without separate approval.

## Coordination
Related INTEL-010, INTEL-014 and ENG-007/ENG-009; no automatic admission or dispatch. First step: reconcile active writer lanes and current main, then implement the smallest verified fixes. Stop on conflicting active scope, unqualified source, missing tests, or release gate.
