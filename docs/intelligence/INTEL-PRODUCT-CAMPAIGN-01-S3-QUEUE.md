# INTEL-PRODUCT-CAMPAIGN-01-S3 queue

Status: admitted bounded Phase 3 engineering segment; nonproduction only.

## Recovery baseline

- Coordination branch: `ops/project-coordination`
- Coordination head read: `9e3505aea2d684f8bf56b9585150bdb1b14e1ada`
- Engineering branch: `implementation/coastal-intelligence-product-campaign-1`
- S2 handoff: `275574b5e1e4b55d95e0bec4bfb9c4d160675eeb`
- Governing scope: Phase 3 Local Impact Evidence foundation in `INTEL-PRODUCT-CAMPAIGN-01-ASSIGNMENT.md`

## Explicit boundary

This segment implements only a private-schema and chat-intake contract. It does not add public local-impact UI, splashover/overwash display, Atlas, Evidence Ledger, Worker/D1, acquisition, schedules, notifications, raw reports, private media, identities, or deployment. The initial Eastern Ave record is a schema fixture only; no real report is committed.

## Work queue

| Package | Scope | State | Acceptance |
|---|---|---|---|
| S3-E0 | Recover Phase 3 authority, baseline and allowed paths | tested | coordination head and S2 checkpoint recorded |
| S3-E1 | Private structured evidence record normalizer/validator | in_progress | exact location, radius, phenomenon, timing, maturity and private-reference boundary |
| S3-E2 | Focused chat-intake follow-up questions | not_started | missing fields produce targeted questions; no raw narrative persistence |
| S3-E3 | Source-native environmental joins and preliminary onset contract | not_started | Camp Ellis + Portland 8418150 join, explicit missing captures, no datum conversion or wind/wave modifier |
| S3-E4 | Public-artifact boundary, deterministic tests, artifact/browser regression and independent review | not_started | no private model in `dist`; full validation and review |

## Restart command

```text
git checkout implementation/coastal-intelligence-product-campaign-1
git log --oneline -5
node --test tests/local_impact_evidence_unit.mjs
```

## Next action

Implement S3-E1 through S3-E3 in a test-only `scripts/intel_*` module, then run the boundary and full repository gates before review.
