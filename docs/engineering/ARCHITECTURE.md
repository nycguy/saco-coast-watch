# Architecture and product separation

## Production boundary

SacoCast remains the established product and is released from `main` through its existing guarded Pages, data-delivery, Worker/D1, and history procedures. The next-generation work is development-only on the active Campaign III branch `implementation/coastal-platform-campaign-3`, inherited from the verified `implementation/sacocast-12h-campaign-2` HEAD; it must produce an independently assembleable local artifact without sharing a production deployment target, subscriber store, notification identity, or mutable production data.

## Preferred evolution path

Use one repository with explicit product configuration, versioned shared coastal data contracts, and separate artifacts/release gates while the second product is exploratory. This keeps source-level scientific processing reusable and avoids premature repository/service duplication. Product-specific presentation, branding, notification policy, and release metadata must remain isolated. A future repository split is reversible only while contracts, provenance, and artifact boundaries are explicit.

| Concern | Shared | Product-isolated |
| --- | --- | --- |
| Source adapters and normalized schemas | Yes, versioned | No direct mutable sharing |
| Provenance, freshness, quality controls | Yes | Consumer-specific disclosure |
| HTML/CSS/JS artifact | No | Yes |
| Branding and product name | No | Yes |
| Alerts, subscribers, Worker/D1 | No | Yes |
| Release and rollback | Common procedure | Independent target and evidence |
| Experimental model output | Only as clearly labelled data | Consumer opt-in |

## Data contract rules

Every shared dataset has a schema version, publication identity, source metadata, geographic coverage, units/datum, issue/valid/retrieved timestamps, freshness/quality state, retention policy, and explicit optional/degraded behavior. Consumers must tolerate absent optional datasets and must not reinterpret stale, missing, or incompatible data as zero hazard. Immutable publication references and whole-publication verification prevent mixed revisions.

## Geographic scale

Locations, stations, marine zones, river basins, estuaries, thresholds, timezones, and source applicability belong in configuration/data contracts, not scattered constants. Southern Maine and coastal New Hampshire remain the validated region. A second-region demonstration is not national coverage and must retain region-specific source and threshold metadata.

## Reversibility test

An implementation is separable only if its local artifact can be assembled, its data dependencies can be listed and pinned, its product configuration can be changed without editing production identity, and its rollback can restore the prior whole publication. No new production infrastructure is created by this campaign.
