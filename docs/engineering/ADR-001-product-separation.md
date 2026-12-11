# ADR-001: reversible product separation

- Status: accepted for development foundations; production adoption not authorized
- Date: 2026-12-11
- Scope: `implementation/sacocast-12h-campaign-2`

## Context

The repository contains the established SacoCast local coastal-conditions application and an expanding regional analytical capability. The owner may operate them as two products, but has not authorized a rename, new repository, domain, deployment, production data store, or service migration. Production SacoCast and its acceptance cohort must remain isolated.

## Options considered

| Option | Strengths | Costs and risks | Decision |
| --- | --- | --- | --- |
| A. Two apps in one repository with separate artifacts/targets | Lowest duplication; simple shared contracts; independent artifact gates | Requires strict product, alert, and release boundaries | **Selected now** |
| B. Separate app repositories consuming shared coastal data | Strong release isolation; smaller consumer repos | Shared-data versioning and coordinated changes become harder | Future option |
| C. Separate apps plus dedicated shared-data repository | Strong ownership and reuse | Highest operational/release complexity and another repository boundary | Defer |
| D. Shared app core with product configuration | Reuses mature UI/data modules; fast experimentation | Configuration leakage can couple UX, branding, and releases | Used inside A, not as the sole boundary |
| E. New production platform/infrastructure | Maximum independence | Cost, migration, security, and authorization burden | Not authorized |

## Decision

Use A with D internally: retain one repository and shared versioned data contracts, while producing product-specific configuration, branding, artifacts, alert identities, and release evidence. The `data/products/v1.json` manifest is the reversible boundary. `SacoCast` remains the established product; `Coastal Intelligence Platform` remains an internal working designation with no public rename. The manifest validator rejects duplicate IDs, reserved/conflicting names, and a second product that points at a production deployment target.

## Consequences

- Shared acquisition and scientific normalization can be reused without duplicating source requests.
- A product can be assembled and reviewed independently before any production target exists.
- Notifications, subscribers, Worker/D1, deployment credentials, and mutable production data remain product-specific.
- A future repository split can consume the same manifest and data contracts, but is not implied by this ADR.
- The manifest is a development contract, not proof of a deployable second product or scientific qualification.

## Release and rollback boundary

Only the existing SacoCast `main` workflow may publish the established production artifact, and only through its existing guarded procedures. The next-generation product has no production target in this campaign. Any future independent release must verify a whole immutable artifact, data-contract compatibility, source limitations, resource budgets, and an independent rollback path before owner authorization.
