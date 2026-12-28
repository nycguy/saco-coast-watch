# ISSUE-014 — Maine coastal model and forecast-verification evidence

Status: `checkpoint_completed_partial_scope`  
Issue: https://github.com/nycguy/saco-coast-watch/issues/14  
Owner lane: Codex research evidence reconciliation  
Branch: `research/issue-14-coastal-model-evidence`  
Baseline: `d5a55a59ab7872b186f785ace5118bce7c876465`  
Registered: 2026-12-28T13:34:05Z

## Objective

Execute the independently eligible, repository-first portion of Issue #14 without duplicating active Work or Codex assignments. Publish reproducible evidence and an honest research checkpoint. This assignment is research-only and does not authorize production, Worker/D1, schedule, subscriber, notification, deployment, paid-service, credential, or external-correspondence changes.

## Bounded scope

1. Reconcile Issue #14 against the latest `ops/project-coordination` register, Software Development Approach v2.5, AGENTS.md, PROJECT_STATE.json, GIS-003/GIS-004, SCI-001/SCI-002, FCST-001/FCST-002, and STORM-001.
2. Produce a source/evidence register for:
   - ME-CFRM provenance, sponsor, technical configuration, release/licensing and data-access questions;
   - operational alternatives named by the issue;
   - January 10 and January 13, 2024 Portland forensic verification;
   - Saco Bay translation limits and existing scientific gates.
3. Reconcile already-published January 2024 observations and forecast-eligibility evidence without reacquiring recovered private archives or reconstructing forecasts.
4. Attempt only zero-cost public-source retrieval available through the approved environment. If external retrieval is unavailable, record the exact failure and leave the source unverified; do not infer from search snippets or retrospective products.
5. Publish a decision matrix, unknowns, stop conditions and a reproducible continuation plan.

## Explicit non-goals and ownership

- Do not write to `main`, application code, production data, Worker/D1, schedules, notifications or release artifacts.
- Do not write to `research/coastal-terrain-and-flood-modeling`, `research/coastal-forecast-verification`, `research/coastal-prospective-capture`, `research/coastal-science-campaign-2`, or `research/storm-2026-12-14-validation`.
- Do not duplicate GIS-003/GIS-004 terrain, SCI-001 bathymetry/datum, SCI-002 integrated science, FCST-001/002 forecast capture, or STORM-001 event collection.
- Do not treat ME-CFRM scenario/hazard products as operational forecasts.
- Do not report forecast accuracy, threshold skill, inundation extent, property/road safety, closure, or local impact claims from unpaired, retrospective, summary, or datum-incompatible evidence.
- Do not send external inquiries or access private storage.

## Scientific gates

- Portland station 8418150 thresholds remain MLLW only. Camp Ellis observations remain native USGS/NAVD88 context until a direct sensor-zero tie is independently qualified.
- A forecast pair requires compatible source identity, location, variable, units, datum, valid time, issue time, quality control and no future leakage.
- No historical as-issued forecast may be invented from current grids, hindcasts, reanalysis, astronomical predictions or post-event summaries.
- No forecast-skill statistic is eligible until the existing FCST gates and minimum cohort requirements are satisfied. Current repository evidence reports zero eligible pairs.
- No dynamic Saco/Camp Ellis model or operational translation may proceed until the GIS-004/SCI-001 continuous-bathymetry, vertical-reference and independent-calibration gates close.
- Unknown, unavailable, stale, malformed and permission-blocked sources remain explicit states, never zero or negative evidence.
- Independent regular-Chat review must verify original evidence and this exact branch head before the assignment can advance beyond partial scope.

## Required outputs

- `docs/research/issue-14/ASSIGNMENT.md` — this immutable scope and gate contract.
- `docs/research/issue-14/EVIDENCE-REGISTER.json` — source, retrieval, provenance, rights and eligibility records.
- `docs/research/issue-14/REPORT.md` — findings, overlap reconciliation, January timelines, model comparison, decision and blockers.
- Exact branch head, blob SHAs, retrieval commands, tests/checks, reviewer disposition and next action in the report.

## Acceptance

Accepted only when every numerical claim is traceable to a repository blob or primary source with URL, retrieval time, units and datum; external source gaps are recorded; no forecast is fabricated; no scientific gate is bypassed; the report is independently reviewed against the immutable branch head; and no production state changes.

## Current stop condition

The current environment could not reach public web pages: the cloud browser returned `ERR_TUNNEL_CONNECTION_FAILED`. Therefore external Maine/NOAA retrieval is not claimed in this checkpoint. Continue with repository-evidence reconciliation only and leave live-source acquisition as a separately reviewable follow-up.

## Recovery

Resume this same assignment on this branch from the latest report and register entry. Do not create another ISSUE-014 session because the branch already exists.
