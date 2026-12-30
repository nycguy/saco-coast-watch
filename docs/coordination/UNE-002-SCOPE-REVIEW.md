# UNE-002 Independent Scope Review

Verdict: HOLD

Review type: independent execution-readiness and scope review  
Reviewed repository: nycguy/saco-coast-watch  
Reviewed ref: ops/project-coordination  
Reviewed assignment: docs/coordination/UNE-002-ASSIGNMENT.md  
Reviewed assignment revision: 2, published in commit 088dda45c4d6dbfce032fb6861cb5c814d8dcc39  
Planning baseline: main d0955b1bb839619ac30030e13654fabfad79b376  
Coordination head observed before this review update: ea95c47d149614bcd976936fa54d2a0f3a2dd1eb

## Decision

The assignment is materially complete after the revision-2 clarifications, but it is not execution-ready for admission. The HOLD is caused by missing admission and writer-isolation evidence, not by authorization to execute UNE-002.

## Review findings

| Area | Disposition | Evidence / condition |
|---|---|---|
| Scope completeness | Resolved | Revision 2 defines the public discovery boundary, explicit non-goals, deferred/blocked handling, and a hard included-only budget. |
| Technical feasibility | Conditional | The five work packages are feasible as a bounded read-only audit and roadmap. The new one-hop discovery boundary and failure-preserving rule prevent an unbounded “entire site” crawl. |
| Existing research overlap | Resolved for scope | The assignment now requires a package-by-package non-overlap matrix and prohibits reacquisition, duplicate qualification, historical rebuilds and a parallel INTEL platform. |
| Data access and reuse | Safe with gates | Public visibility is separated from automation, retention, display, redistribution and derivative rights. UNE-001/DATA-003 rights remain unresolved for UNE archives and station families; no such data may be acquired or republished by UNE-002. |
| Scientific integrity | Adequate for planning | Identity, datum, QC, issue/valid time and observation/forecast/derived role are mandatory. Unmatched evidence must be unknown/ineligible, not zero skill. Portland MLLW thresholds remain station-scoped. |
| Acceptance criteria | Resolved | Exact public-safe artifacts, a bounded request ledger, non-overlap traceability, a deterministic validator, fail fixtures and an allowed-path check are now required. |
| Writer isolation | HOLD | No verified target branch or exclusive fenced writer lease/path-ownership record is present. |
| Production safeguards | Pass as scope | The assignment forbids app, main, workflow, dependency, deployment, Worker/D1, subscriber, schedule, notification and production changes. No execution or production action occurred in this review. |

## Existing-evidence overlap check

- UNE-001 at 1b8bb1e406bd363faf42d42df9a066b6e029def4 and DATA-003 at 1e2e2d588d060c1097cbd69a0604f167ab1f4ec8 establish the prior UNE profile and durable archive recovery. UNE reuse permissions remain unresolved; UNE-002 may cite their public-safe reports and rights decisions but must not reacquire or re-profile those archives.
- LIVE-001 at 2aa846933f1ae83bace3e64412877ba34b61050a provides a broad operational-source inventory. UNE-002 may identify incremental UNE interface/service-contract gaps, but must not repeat its source acquisition or private-archive work.
- FCST-001 at 478c914c070ac5619ce72ed41be3cdb62127b6d4, FCST-002 at 9cdb8837e952551ae2cdd2ef21f9d3e25e6e6e5b, and FCST-003 at ff562743985066f5a80738912a11d1ad41283376 report zero eligible forecast-skill pairs or production activation readiness gaps. UNE-002 must not create a new forecast-verification cohort or claim skill.
- GIS-004/GIS-005 and SCI-002 retain unresolved bathymetry, datum, calibration and spatial-validation gates. UNE-002 can document UNE's model/interface limitations and cite those gates; it cannot qualify a flood model or convert local references.
- COASTAL-INTELLIGENCE-ROADMAP.md already defines the INTEL decision-centric product packages. UNE-002 is an external-platform/interface and service-contract audit feeding that roadmap, not a parallel intelligence product or implementation campaign.

## Admission blockers

1. The register still records UNE-002 as proposed_scope_independent_review_pending; no immutable admission intent or provider receipt is recorded.
2. The assigned output branch implementation/une-benchmark is absent at the review date.
3. No exclusive writer identity, fenced lease epoch or path-ownership record is available; active-writer non-overlap is therefore unverified.
4. The designated execution model and included-usage/no-paid-fallback receipt are not evidenced in the repository.
5. All dependency heads must be refreshed at admission against the current coordination and main refs; the assignment's stated baseline must not be treated as current authority without that refresh.

These blockers require coordinator/controller evidence. They cannot be solved by UNE-002 execution, by creating the output branch inside this review, or by assuming that a quiet branch means no writer.

## Required path to reconsideration

Reconsider only after the coordinator records the exact current baseline, creates or verifies the assigned isolated branch, records the exclusive writer lease and permitted paths, verifies the actual model and included allowance, refreshes dependency heads, and confirms no overlapping writer. The eventual result must still receive a fresh independent scope/result review against the exact immutable candidate commit.

No UNE-002 work was executed. No production, main, workflow, Worker/D1, subscriber, schedule, notification or cost state was changed.
