# ENG-008 Campaign VII owner report

Date: 2026-12-12 UTC  
Branch: `implementation/coastal-platform-campaign-7`  
Baseline: `556ae32721033547d547dafc543a83a532d4c56b`  
Code checkpoint: `b8e1507cf65890dc5f417a15408de54ffb3c73b9`

## Outcome

Campaign VII independently qualifies a nonproduction static review candidate
and the engineering notification safety boundary. Production readiness is not
closed: owner iPhone/Safari acceptance, QA-001 applicability acceptance,
NOTIFY-004/005, GIS/source and scientific gates, OPS-001 and owner release
authorization remain open.

## Delivered

- Candidate builder and independent qualifier produce candidate
  `sacocast-campaign7-b8e1507cf658` with 51 hashed datasets, visible Campaign
  VII identity, distinct PWA short name, scoped push worker and explicit
  development-only/no-production metadata.
- Manual-only GitHub artifact workflow packages the candidate for seven days;
  it does not deploy Pages or enable a recurring job.
- Shared notification metadata eligibility is enforced before email and Web
  Push threshold evaluation. Source capture time is distinct from forecast
  valid time; research-only, stale, future and malformed readings fail closed.
- QA-001 was run from a clean worktree at the verified harness revision. Its
  four unit tests pass; the legacy full-dist runner retains three P0 artifact
  contract findings and one online-first offline finding against this distinct
  platform candidate. They are documented, not relabelled as green.
- Exposed private Drive links were removed from the public LIVE-001 report;
  no private source bytes or identifiers were added.

## Tests

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -q` | 356 passed |
| `node --test tests/*.mjs alerts/test/*.test.mjs` | 272 passed |
| Candidate qualifier | Passed; 51 datasets, 8 public locations |
| Campaign VII browser smoke | Passed locally at six views and 320/375/390/430/768/1440 CSS px; zero permission calls; atlas fallback passed |
| `bash scripts/validate-local.sh` | Stopped at legacy remote-tile gate after deterministic/Node/artifact stages; 0/18 tiles, blank fraction 0.9871 |
| HTTPS preview retrieval/render | Not independently verified: server and Cloud browser both returned `ERR_TUNNEL_CONNECTION_FAILED` |

The configured owner preview URL is:

`https://e36f42a1352481918fc1485c91b7d4ab--8765--preview.chatgpt.site/`

It is an authenticated Cloud preview, not a public deployment. Open it from
the authorized owner client/iPhone to complete the review route check. The
physical acceptance procedure is separate and no Safari/iPhone pass is claimed.

## Open gates and restrictions

The release matrix is the authoritative consolidated view in
`RELEASE-READINESS-MATRIX.json`. ENG-008 did not merge to main, deploy Pages,
write Worker/D1, change subscribers/VAPID/schedules, send a notification,
change the OPS-001 cohort or promote SCI-002/GIS-005 research. Portland
12/13/14 ft MLLW thresholds and all datum/source/missingness restrictions are
preserved.
