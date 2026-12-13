# ENG-009 review-hosting decision dossier

Evidence captured 2026-12-13 UTC for Streams D/E. This is a read-only
reconciliation of the already-qualified Campaign VIII candidate. It does not
retry the unchanged HTTPS tunnel, provision a host, modify production, or
change application code.

## Exact candidate under review

| Item | Evidence |
| --- | --- |
| Assigned branch | `implementation/coastal-platform-campaign-8` |
| Implementation commit | `1f0a38f91ffef7a816a15cf95d5ed923ecb6b8d3` |
| Published checkpoint | `baf7115ee56d9ab8946749bc33cc15a4a366f873` |
| Candidate ID | `sacocast-campaign8-1f0a38f91ffe` |
| Build timestamp | `2026-12-13T00:16:54Z` |
| Candidate root | `work/campaign8-road-qc-review` |
| Candidate contents | 76 files, 26,985,411 bytes |
| Deterministic candidate tree digest | `dc2050d650a7b0c0255dc3c702fe8577dc62cc7b4b4bc41f9a4c93cb2afbff54` |
| Publication manifest | `d47769ddefed9069`, 55 datasets, 4,965,712 listed dataset bytes |
| GIS-005 compact package | 27 artifacts, 25,445,058 bytes |
| Candidate metadata | `data/review-candidate.json`, 1,384 bytes, SHA-256 `19c0a309ee3519aba082b0deccb2964039590753013fc6453d68e6c5960b6544` |
| Review boundary | Development-only, nonproduction static review; no production target, Worker/D1, subscriber enrollment, or recurring job |

The candidate was qualified before the current working-tree changes. At
inspection time the branch also contained uncommitted changes to application,
candidate-builder, qualifier and smoke-test files plus an untracked Extension
IV fixture. This dossier does not include or certify those changes; they were
left untouched.

## Preview and runtime evidence

The managed environment currently reports a connected, running environment and
one configured portal:

`https://e36f42a1352481918fc1485c91b7d4ab--8765--preview.chatgpt.site/`

The portal is configured as an HTTP service on port 8765 behind the HTTPS
preview URL. Configuration is not proof that the candidate is responding.
Read-only local inspection found a `python3 -m http.server 8765 --bind
0.0.0.0` process and a listener on `0.0.0.0:8765`, but direct requests to
`/`, `/research.html` and `/data/review-candidate.json` returned an empty reply
(`RemoteDisconnected`/`curl: Empty reply from server`). The prior independent
permitted-browser result for the same portal remains
`net::ERR_TUNNEL_CONNECTION_FAILED`. No tunnel retry was made in this stream.

Therefore:

- `https_render_verified: false` and Safari access is not claimed.
- Local screenshots and browser smoke are evidence of the assembled artifact,
  not owner-accessible hosting.
- The candidate must be served from the exact source commit above if an owner
  preview is authorized; a changed working tree must receive a new candidate
  identity before review.

## Isolated HTTPS options

| Option | Isolation / privacy | Cost boundary | Current decision |
| --- | --- | --- | --- |
| Existing Cloud preview portal | Intended isolated preview; no production data path evidenced | Existing configured capability; no new spend | Owner must provide a changed runtime/portal condition before another check; current render is unverified |
| Local listener or ZIP | Local-only or file delivery; not a Safari HTTPS review | `$0` | Not an owner review URL |
| New owner-authorized zero-cost private preview | Can be acceptable only with access scope, expiry, sanitized candidate and no credentials/restricted source exposure | Must be hard-capped at `$0` with billing lock | Owner decision required; not provisioned |
| Production GitHub Pages, production Worker/D1, DNS or a new account | Breaks the production and deployment boundary | Not acceptable as an implicit action | Prohibited without separate owner authorization |

The safe default is to keep the candidate as a manually delivered, sanitized
review artifact. Any owner-selected isolated host must preserve no production
connection, no subscriber or push state, no Worker/D1 binding, no credentials
in the artifact, and no public redistribution of restricted research source
material.

## Physical iPhone/Safari/Home Screen/VoiceOver checklist

This is a manual acceptance protocol, not completed evidence. The owner should
record the exact candidate ID and URL with each result.

1. Open the exact HTTPS URL in Safari on the named iPhone; record iOS version,
   device model, timestamp and candidate ID.
2. Load the root route and `research.html`; confirm no certificate, mixed
   content, asset, service-worker or console error blocks the review.
3. At the narrow viewport, exercise touch targets, Atlas/map fallback, research
   filters, playback controls, scrolling, orientation and safe-area insets.
4. Use **Add to Home Screen**, launch standalone, repeat the root and research
   checks, and confirm refresh/offline behavior is limited to the documented
   static review boundary.
5. Enable VoiceOver and verify landmarks, headings, button names, focus order,
   dialog dismissal, map/list fallback, visible focus and no clipped or
   unreachable content.
6. Confirm roadway values retain research-only terrain-centerline,
   near-intersection and unsupported-pavement semantics. Do not interpret them
   as a closure, access, flood, safety or pavement survey.
7. Do not enroll a real subscriber or send a real notification from this
   candidate. Notification/device acceptance remains a separately authorized
   NOTIFY-004/005 gate.

## Release and rollback gate order

1. Lock the candidate identity to the source commit, candidate tree digest and
   publication manifest above.
2. Obtain owner approval for one isolated HTTPS transport, its access scope,
   expiry and hard `$0`/privacy controls; independently render the exact URL.
3. Complete the physical Safari/Home Screen/VoiceOver protocol and retain
   owner-recorded evidence.
4. Resolve or owner-accept the QA-001 legacy route and map/tile applicability
   findings; do not convert the known tile limitation into a false pass.
5. Keep OPS-001 reliability acceptance, FCST-002 research activation and
   NOTIFY-004/005 notification qualification as separate gates.
6. Obtain explicit owner production-release authorization. Only then may the
   established deployment sequence be considered; this checkpoint performs no
   merge or deployment.

If review fails, expire or stop the isolated preview and retain the last
verified candidate. A later production rollback must use the existing
production preflight and last-known-good publication/Pages procedure; this
candidate introduces no new production rollback target, Worker/D1 state,
schedule, subscriber record or notification state.

## Smallest owner decision

Provide a working authorized isolated HTTPS URL for this exact candidate, or
explicitly choose and authorize a zero-cost isolated hosting path with scope
and expiry. Until then, HTTPS rendering and physical-device acceptance remain
open and no release authorization is implied.
