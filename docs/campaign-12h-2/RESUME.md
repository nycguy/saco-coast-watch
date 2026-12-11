# Campaign II Resume

Read this file and `CAMPAIGN-STATE.json` first. The campaign branch is `implementation/sacocast-12h-campaign-2`.

Baseline is cumulative commit `88a41706920bab39c8def122da8410c8434c2045`, verified as descended from the supplied checkpoint `29a7f008b8cb51d884c3b8378c0805103f3214f3`. The prior research branch is `research/sacocast-next-generation` at `05e191d6`; its 31 deliverable categories and explicit scientific gates were reviewed.

## Exact next task

WP01 and WP02 are complete as development implementations. A real NWS GYX/70,49 wave-height response is durably captured in `evidence/forecast-archive.json`; it is structurally valid but late and explicitly ineligible, so it is not misrepresented as continuous archival or accuracy evidence. The next task is WP03: expand the historical event library with authoritative compact records and fixed-window comparisons, preserving roles and limitations.

## Release restrictions

The protected 72-hour operational acceptance cohort is collecting from `2026-12-10T02:00:52Z` through earliest completion `2026-12-13T02:00:52Z`. Do not merge, deploy, alter schedules, touch subscriber records, or send notifications. Preserve authoritative discovery, immutable publication, SHA-256, atomic activation, LKG fallback, independent data delivery, historical capture, and existing Worker/D1 behavior.

## Recovery rule

After each coherent implementation: run focused tests, critically review scientific boundaries, record durable evidence, commit implementation, update state in a second commit, push both commits, and select the next task. Never claim temporary `/tmp` output as durable evidence.
