# Open-Source Repository and Agent-Skill Qualification

Inspection date: 2026-12-12. Revisions are recorded to make future activation reproducible. Current upstream heads are evidence snapshots, not production dependencies.

| Resource | Inspected revision | License / rights note | Fit | Decision |
| --- | --- | --- | --- | --- |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `24355cfcc5296872bd9ebda9fe523f8b92230075` | MIT | High-value design-search and token ideation skill. Prior SacoCast use is pinned separately at `968fb3156775cd86f2b2be8652fa25971b9ecacd`; its generated category and style need human review. | Research-only reference. Do not add runtime or blindly execute generator output. |
| [Anthropic Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | repo `c82f95bc9d46711013adb11f692bcd915f559ce0` | Skill declares terms in repository `LICENSE.txt`; no SPDX inferred here. | Strong guidance against generic SaaS-card and ornamental AI defaults; useful for deliberate visual decisions and critique. | Apply principles manually. Do not install into production or treat as a component library. |
| [Esri Calcite](https://github.com/Esri/calcite-design-system) | `8ac076042f1b40303d81fc74d5f7d6c8bb1c6fee` on `dev` | Esri MLA, all-rights-reserved / redistribution restrictions in component README and official license text. | Excellent panels, sheets, alerts, tokens, accessibility guidance and geospatial interaction patterns. | Do not bundle or copy code/assets without legal review. Borrow patterns only; current framework-free architecture remains. |
| [USWDS](https://github.com/uswds/uswds) | `5775d507a62a81bfa28015746bcdce17bd083f8a` on `develop` | Mostly CC0/public domain with Apache-2.0, SIL OFL and MIT exceptions listed in `LICENSE.md`. | Strong accessible component, token, plain-language and government content patterns. | Pattern/reference source. Do not add the full Sass/JS bundle unless a later architecture decision justifies it. |
| [Playwright](https://github.com/microsoft/playwright) | upstream `dcbcc870499b8c4f05da35d9a52cc9c930cc5b7a`; SacoCast pin is 1.60.0 in current test evidence | Apache-2.0 | Best fit for deterministic mobile/desktop interaction, screenshots, trace evidence and browser regressions. | Continue existing pinned test-only use. No production runtime. |
| [axe-core](https://github.com/dequelabs/axe-core) | `6890d81f92f698fd384f967827ac65a9413af196` on `develop` | MPL-2.0 | Strong automated WCAG checks; repository states average automated coverage around 57% and reports incomplete cases. | Add as dev/test-only UX-002 check, never claim full conformance from a clean scan. |
| [MapLibre GL JS](https://github.com/maplibre/maplibre-gl-js) | `7f8c5489e12a60171e63d2b6e505aec03a39c355` | BSD-3-Clause, per repository README/license | Good vector-tile/style-spec foundation, keyboard handler and layer model. WebGL adds failure/performance/tiles complexity. | Evaluate in a bounded spike against existing Leaflet. No replacement in UX-001. |
| [Engineering Framework](https://github.com/nycguy-apps/engineering-framework) | `4d4b7f0b022bd57490c76cf6db98484486ec91d0`, pinned in SacoCast `.engineering/PIN.json` | Repository terms and application pin govern reuse | Provides recovery, acceptance, evidence, cost and deployment separation. | Continue using the reviewed pin and repository-local guidance. No new installation required. |
| [GOV.UK Frontend](https://github.com/alphagov/govuk-frontend) | `007e7a0fad55f388fd531978bf6f417c2595b456` | MIT code; documentation Crown Copyright/Open Government Licence 3.0 | High-quality task, error, summary, inset, warning and accessible form patterns. | Additional reference source; borrow interaction/content patterns, not branded assets. |
| [Observable Plot](https://github.com/observablehq/plot) | `62218fd24dfecf1378ce91862eff9c29c5f829aa` | ISC | Expressive grammar-of-graphics charts and accessible table/mark thinking. | Optional research tool; do not replace the current small SVG chart without bundle/interaction proof. |

## Evaluation conclusions

### UI/UX Pro Max

Useful for generating candidate directions, search vocabulary and a preliminary token set. The existing SacoCast validation proves that an isolated prototype can be built and tested with it. It does not prove scientific appropriateness, accessibility, brand fit, source semantics or maintainability. Its current README advertises large searchable style/rule sets and a generator, but generated output must be treated as a proposal. For SacoCast, its “sensor dashboard” and atmospheric treatment are a source of ideas, not an adoption decision.

### Anthropic Frontend Design

Useful as a critique lens: ground choices in the real subject, avoid generic card kits, use typography and structure intentionally, and review motion. It is guidance for an agent, not a tested UI framework. The license and agent execution boundary should be preserved; no production skill installation is required.

### Calcite and USWDS

Calcite is stronger for geospatial application patterns but has a material Esri licensing boundary. USWDS is stronger for public-service content, accessibility and token discipline with mixed licensing that must be preserved. Both should inform the local design system. Neither should be introduced as an unexamined dependency.

### Playwright and axe-core

Together they form the right UX-002 verification pair: Playwright for behavior, viewport, screenshots and trace; axe-core for automated DOM rules. Neither replaces manual keyboard, VoiceOver, zoom, touch, map semantics or user testing.

### MapLibre

MapLibre is technically credible and permissively licensed, but the map itself is only one part of the product. Tile/style licensing, WebGL availability, bundle weight, keyboard semantics, feature accessibility, offline behavior and source fallback must be tested. Existing Leaflet is already present and validated, so migration has no UX-only justification.

## Safe activation protocol

1. Pin exact revision and license record.
2. Run the tool or library only in an isolated research branch or test environment.
3. Inspect generated source and dependency tree; reject network calls, telemetry, paid services or secret requests.
4. Preserve source attribution and licenses.
5. Add deterministic tests and artifact-size checks.
6. Seek an owner decision before changing Campaign IV or production.

