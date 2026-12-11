# SacoCast engineering governance

This is the durable index for repository-level engineering rules. `AGENTS.md` is the concise mandatory entry point; these documents provide the detail needed for implementation, review, and release. Rules are ordered by authority:

1. User authorization and explicit production restrictions.
2. `AGENTS.md` and `PROJECT_STATE.json`.
3. The pinned recovery skill at `.agents/skills/engineering-recovery/SKILL.md` and its reviewed framework commit in `.engineering/PIN.json`.
4. This directory and the existing authoritative deployment/data/scientific documents.
5. Campaign notes, reports, and temporary evidence.

When documents disagree, inspect actual code and workflow history, preserve the safer production interpretation, and record the discrepancy in the campaign decision log. Never solve an ambiguity by resetting history or broadening production access.

## Governance documents

- [Architecture and product separation](ARCHITECTURE.md)
- [ADR-001: product separation](ADR-001-product-separation.md)
- [Data, science, and source quality](DATA-AND-SCIENCE.md)
- [Validation, testing, and release](VALIDATION-AND-RELEASE.md)
- [Environment, security, and resource limits](ENVIRONMENT.md)

## Required session sequence

1. Inspect `git status`, branch, exact HEAD, `PROJECT_STATE.json`, `AGENTS.md`, and the pinned recovery skill.
2. Fetch and inspect authoritative remote refs; do not assume a report describes the current branch.
3. Identify production, development, evidence, and durable-data boundaries before editing.
4. Make one coherent, reversible change with deterministic tests and explicit scientific limits.
5. Run the narrowest relevant checks, then `bash scripts/validate-local.sh` before a release-sized checkpoint.
6. Commit implementation and checkpoint/state separately. Push only the authorized development branch.
7. Record durable evidence, maturity changes, blockers, resource impact, release restrictions, and the exact next task.

## Framework pinning

The recovery instructions are repository-local and pinned by `.engineering/PIN.json`. A framework revision is not silently adopted: inspect its diff, run the recovery checks, update the pin and evidence, and review any changed instructions before use. If the skill cannot be read, record the limitation and follow the conservative rules in `AGENTS.md`.

## Standing prohibitions

Do not deploy next-generation functionality, modify `main`, alter production Worker/D1/subscribers/schedules, send live notifications, weaken tests, disable TLS verification, fabricate scientific values, or treat fixture-only or research-only functionality as operational.
