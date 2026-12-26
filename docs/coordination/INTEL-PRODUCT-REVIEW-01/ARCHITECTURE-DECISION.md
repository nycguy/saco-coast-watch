# INTEL-PRODUCT-REVIEW-01 | Architecture decision proposal

## Decision

Adopt distinct modes within one SacoCast online-first PWA, using the current production application and data, publication and notification boundaries as the system of record.

This is a product-direction proposal only. It does not authorize implementation, merge, deployment, Worker/D1 mutation, schedule changes or notification changes.

## Target topology

- One public root: the existing SacoCast URL remains the default and only operational entry point.
- One data contract: live, captured, derived, research and unavailable states carry source role, identity, location scope, units, datum, issue/retrieval/valid times, freshness, quality and qualification.
- One operational shell: the production frontend owns current rendering, fallback and release artifact behavior.
- Three modes: Signal Board for current/outlook decisions; Coastal Atlas for map, camera and qualified local evidence; Evidence Ledger for historical events, source records and replay.
- One notification identity: a single manifest/service-worker identity, single preference model and one protected Worker/D1 backend boundary.
- One research boundary: unvalidated models, terrain hypotheses and impact experiments remain clearly labelled and do not feed operational summaries or notifications.

## NG disposition

ui-prototype/ should become a design fixture or candidate route, not a parallel operational application.

It may continue to support visual hierarchy experiments, deterministic fixture rendering, mobile layout studies and component-level design review. It may not be the source of current data, official alert text, notification decisions or scientific semantics unless it consumes the same reviewed publication and passes the same tests. A future engineering package should either port selected NG components into production modules or make NG a thin presentation layer over exact production contracts.

Keeping an independently loaded stale public route is not an acceptable end state.

## Rationale

Production has mature source loading, publication integrity, last-known-good handling, source-age labels, event history and hosted browser evidence. Replacement would create a second reliability surface and risk regression.

Production also distinguishes observed water, tide prediction, NOAA guidance, NWS forecast-point guidance, offshore buoy data, alerts and camera context. NG's current public state demonstrates why a separate simplified data path is unsafe: stale values and generic alert placeholders can look polished while losing qualification details.

One PWA, one publication pipeline and one notification identity minimize free-tier load, test duplication, support burden, cache/version drift and migration risk.

## Non-negotiable boundaries

- No cached or stale value may be labelled current.
- No Portland threshold may be copied to Camp Ellis, a beach, road or property.
- No offshore buoy value may be labelled shoreline or breaking-wave measurement.
- No official alert may be replaced by a SacoCast-derived severity.
- No local road/property/splashover prediction may enter operational UI without its own qualified science and validation.
- No notification class may send on missing, stale, malformed, conflicting or datum-incompatible input.
- No physical-iPhone acceptance may be inferred from browser emulation.

## Reversal criteria

Reconsider replacement or separation only after an immutable candidate demonstrates parity and improvement on identical scenarios:

- all current production decision primitives remain available;
- no stale, missing or fallback regressions;
- zero unsupported claims in independent review;
- at least the existing usefulness target on applicable questions;
- better median time-to-answer or materially better correct decisions;
- complete artifact, accessibility, browser and physical-iPhone evidence;
- one identity, migration, rollback and operational-cost plan.

No current evidence meets these conditions.

## Required next engineering scope

A future implementation assignment should be limited to a decision-first shell and contract-preserving rearrangement. It should not combine local modeling, notification deployment, new source acquisition or full historical redesign. The assignment must include exact paths, a baseline commit, route parity, current/stale/missing/conflict fixtures, desktop/mobile browser evidence and rollback.
