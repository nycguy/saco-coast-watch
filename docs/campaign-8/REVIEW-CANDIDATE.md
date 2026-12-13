# Campaign VIII review candidate

Build from the exact assigned-branch commit with:

```bash
python3 scripts/build_campaign8_candidate.py --output work/campaign8-review --offline --commit "$(git rev-parse HEAD)" --branch implementation/coastal-platform-campaign-8
python3 scripts/qualify_campaign8_release.py work/campaign8-review --review-url https://<authorized-preview>/
```

The review route is `research.html` inside the assembled artifact. It is
development-only, has no production endpoint, and uses an explicit non-
observational fixture. The candidate also records the verified 27-artifact
GIS-005 compact package and SCI-002 Extension II checkpoint, without copying
the private archives.

The final candidate is `sacocast-campaign8-9f1e77041e4c`, built from
`9f1e77041e4cbff886953a52755dbb81a52563a3`, with 65 hashed datasets. It pins
SCI-002 Extension IV `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40` and its
research-only pavement-ground consumer, plus the byte-verified Extension V
and VI research consumers from the corrected SCI-002 handoffs.

It also consumes SCI-002 Extension VII source checkpoint
`53de6e622415fa63e7f90763d70ce465719b86b5` and producer basis
`1878e165295329eb4cfe5d2567b1bd14fd0f0889`. The candidate includes exact
compact products for a six-window station-scoped historical atlas, offshore
NDBC QC, forecast-pair qualification, hypothetical road-network sensitivity,
exact-AOI building attributes and terrain uncertainty. The Science view is
interactive and mobile-first; all Extension VII values remain descriptive
research evidence and are excluded from alerts, forecasts, closures and
production.

The V panel preserves modeled scenario separation and the corrected 76/30/
7,231.82 m aggregates. The VI panel preserves native datum wording,
provisional/event roles, source scores, exact-AOI footprint scope, tidal
crossing metadata and empty-query-not-absence semantics. Neither extension is
operationally eligible.

It also carries the permission-cleared roadway QC consumer contract from
`3b171b69d7a2b136b3c35e31d8403ce78c054f6d`. Atlas review exposes the two
qualified near-intersection targets and their source/date/CRS/units/datum,
native sampling method and cell offsets. All 145 values remain
`terrain_centerline_candidate`; pavement survey and operational use are
explicitly unsupported.

A working HTTPS URL must be independently rendered and recorded with the exact
candidate SHA before Safari readiness can be claimed. The configured Cloud
portal remains unavailable from the permitted browser
(`ERR_TUNNEL_CONNECTION_FAILED`). The local browser smoke and screenshots are
review evidence only, not hosted or physical-device acceptance.

## Current E0–E8 candidate

The superseding candidate is `sacocast-campaign8-ba6a26de2781`, built from
`ba6a26de278126bd8967a25dd12c7cd727b95844`, with 73 hashed datasets. Its
publication manifest is 27,167,483 assembled bytes with SHA-256
`e1b7a14758985e18a658aa29b7e2f964ce138223ed897542c4538bd71d6fb0de`.

SCI-002 Extension VIII is pinned at
`7406a92a184c76f938e70476ee16dcbd0541d2be`; the candidate includes the
hash-bound archive atlas, CSV event catalogue, cross-station qualification,
road topology, building/protective inventory, scientific gate matrix and source
manifest. The independent qualifier verifies every declared byte/hash and the
98-row catalogue. Evidence Ledger search/filter/detail and Science spatial
controls passed at 390/1440 CSS px.

The configured HTTPS portal remains unavailable and no physical iPhone claim
is made. Do not merge or deploy this candidate.

## Superseding integrated notification/full-backlog candidate

The current code checkpoint is `c14a3483e4261afd227bbf5cb5b456bb0736ddbe`.
The candidate `sacocast-campaign8-c14a3483e426` is assembled from the clean
assigned branch and qualifies with 91 datasets, including 19 sanitized
SCI-002 full-backlog products. The evidence explorer exposes archive,
native-datum, terrain/network, infrastructure, synthetic-physics and forecast
gate views without promoting any research result to operations.

NOTIFY-002 branch `736ff01` and NOTIFY-003 branch `d1b9181` are published and
integrated. The root Alerts surface and bounded backend implement the
canonical quiet-hour/timezone/critical-override contract; 7 focused UX tests,
134 Worker tests and 283 repository-wide Node tests passed. Migration 0007 is
documented and tested only; it was not applied to live D1.

The candidate remains development-only. The configured HTTPS portal still
returns `ERR_TUNNEL_CONNECTION_FAILED`; physical Safari/Home Screen/VoiceOver,
NOTIFY-004/005, OPS acceptance and production authorization remain open.

## Superseding final-readiness candidate

The candidate `sacocast-campaign8-3f0626762bf4` is built from
`3f0626762bf4f8e39a02f7c1f8cd9c672b741846` and includes SCI-002 continuation checkpoint
`36c268fe7f52c8b484ed7a73f936db455f106057`, exact handoff/manifest copies,
and the hash-bound continuation consumer. It contains 93 datasets and exposes
interactive benchmark, terrain and gate focus controls while preserving
research-only restrictions, the 0.17 m roadway derivative discrepancy and
Island View Avenue/Street distinction.

Independent qualification passed with 399 Python and 283 Node/Worker tests,
5 continuation consumer tests, and responsive browser smoke at
320/375/390/430/768/1440 CSS px. The configured HTTPS route remains blocked
by `ERR_TUNNEL_CONNECTION_FAILED`/HTTP 403; local smoke is review evidence,
not hosted or physical-device acceptance. Do not merge or deploy.
