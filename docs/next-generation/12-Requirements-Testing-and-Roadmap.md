> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Requirements, Testing and Roadmap

All requirements below are proposals, not production authorization. RTM connects capability, evidence, experiment and acceptance. Capability-level requirements remain incomplete for the full requested scope.

Priority method: score value/coastal relevance/data/science/feasibility/cost from1–5 and divide by effort plus maintenance; scientific and zero-cost failures are hard vetoes, not averaged away by high value. Current backlog scores are provisional judgments, not measured user research. Alternative sequence “model/map first” rejected because calibration dominates dependencies; “complete visual redesign first” delays data contracts and risks regression. Chosen sequence preserves independent value.

Phase0: finish actual72-hour acceptance through existing independent validation, inspect failed/missing/cancelled windows and current head SHAs; research does not disturb it. Owner review required before any production work.

Phase1 (1–2 engineer-weeks): sea-state discoverability, terminology/source states and navigation improvements. Preserve tide/calendar/CSV/alerts/cameras; run full baseline and mobile/deep-link tests. Rollback shell only. Benefit: existing information easier to find.

Phase2 (3–5 weeks): issued-series archive contracts, source applicability profiles and aligned outlook. Split archive and UI into independently deployable increments; no requirement to wait for statistical skill. Native timestamp/horizon/datum tests, checksum/LKG regression and explicit optional-feed failure required. Benefit: trust and comparison without unsupported local precision.

Phase3 (3–6 weeks): reviewed historical dossiers, searchable lazy history, beach source only after permissions/data contract, rights-cleared camera playback enhancements. Each source is independently gated; no bundle release dependency. Acceptance includes evidence completeness, no fictitious forecasts, no-advisory ambiguity, actual frame gaps and byte budgets. Benefit: year-round/historical usefulness.

Phase4 (1–2 weeks initial design plus measured delivery work): notification location/categories/quiet hours after data and quota replay. Additive migration, mocked delivery/dedup/expiry/retry and prior-preference preservation. Worker/D1 release separate from UI; no live subscriber tests in research.

Advanced wave/runup/compound/inundation: unestimated research program with external calibration evidence, not scheduled implementation. Do not include in8–15week product planning envelope.

Cross-cutting acceptance: malformed/missing/stale must remain explicit; reject datum/geography mismatch; stop at actual horizon; conflicts remain visible with precedence explained; partial outages never erase valid official warnings; corrupt publication never mixes revisions; responsive and keyboard paths preserve existing tasks; notification failures never fabricate delivery or all-clear. Second-pass review must falsify each ready claim and inspect diff/security/cost boundaries. Required production evidence is more than this checkpoint supplies.
