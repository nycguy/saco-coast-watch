# ENG-009 review-hosting decision dossier

Evidence captured 2026-12-13 UTC for Streams D/E. This is a read-only
reconciliation of the already-qualified Campaign VIII candidate. It does not
retry the unchanged HTTPS tunnel, provision a host, modify production, or
change application code.

## Exact candidate under review

| Item | Evidence |
| --- | --- |
| Assigned branch | `implementation/coastal-platform-campaign-8` |
| Implementation commit | `f0ea6cf4d008701cd530366bf7792c19ca8b3866` |
| Candidate ID | `sacocast-campaign8-f0ea6cf4d008` |
| Candidate root | `work/campaign8-final` |
| Candidate contents | 58 hashed datasets; exact review screenshots captured for research, roadway QC and Extensions V/VI |
| Publication manifest | `a9d6c485af6060df`, 58 datasets, SHA-256 `344f31581f7a2893168fa2e91df2777d26eeb0dc74e682dbb137964486e5a2d2` |
| Candidate metadata | `data/review-candidate.json`, 2,125 bytes, SHA-256 `5112baeb44ad377051f57a6fc8f2bd602683f8fcaf80e4eee3454af50137aa59` |
| GIS-005 compact package | 27 artifacts, 25,445,058 bytes |
| Candidate source | Clean source tree enforced by `scripts/build_campaign8_candidate.py`; no uncommitted application changes are part of this review record. |
| Review boundary | Development-only, nonproduction static review; no production target, Worker/D1, subscriber enrollment, or recurring job |

The final candidate was rebuilt and qualified from the exact implementation
commit above. Extensions IV, V and VI and the optional-webcam resilience
contract are included in the tested source candidate; no uncommitted
application changes are part of this review record.

## Preview and runtime evidence

The managed environment currently reports a connected, running environment and
one configured portal:

`https://e36f42a1352481918fc1485c91b7d4ab--8765--preview.chatgpt.site/`

The portal is configured as an HTTP service on port 8765 behind the HTTPS
preview URL. Configuration is not proof that the candidate is responding.
The prior independent permitted-browser result for the same portal remains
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

1. Lock the candidate identity to the source commit, candidate ID and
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

## Consolidated candidate reconciliation

The superseding candidate is `sacocast-campaign8-38fd0c37d713`, built from
`38fd0c37d713b64f94dfd94466803da64f67207a`, with 58 datasets. Its assembled
root contains 79 files / 27,008,332 bytes before local evidence screenshots and
82 files / 31,478,301 bytes including the three local screenshots. The exact
metadata is 2,125 bytes with SHA-256
`dae4b20e596c06bf349c506a516792c96f0907558d8d366d38e57584d32e0269`; the
candidate was qualified from a clean tree. (The pre-screenshot assembled byte
count is intentionally recomputed by the owner from the supplied artifact if
transport packaging changes.)

The local evidence screenshots are under
`work/campaign8-final-38fd0c3/screenshots/`, not the historical
`work/campaign8-consolidated-final/screenshots/` path. Local Chromium smoke
passed for the integrated Extension V/VI panel, research gallery and roadway
consumer at 390/1440 CSS px. This does not change `https_render_verified:
false` or establish physical Safari acceptance.

## Extension VII review identity

The current exact review artifact is `sacocast-campaign8-9f1e77041e4c`, source
commit `9f1e77041e4cbff886953a52755dbb81a52563a3`, with 65 datasets and the
qualified Extension VII consumer. Local Chromium review is evidence of the
assembled route only. The authorized HTTPS portal remains
`ERR_TUNNEL_CONNECTION_FAILED`; no new host, account, upload or production
Pages change was created. Safari/Home Screen/VoiceOver remains owner-gated.

## Current owner-review identity

The exact current candidate is `sacocast-campaign8-ba6a26de2781`, built from
`ba6a26de278126bd8967a25dd12c7cd727b95844` with 73 datasets. Local Chromium
rendering and responsive screenshots are evidence of the assembled artifact
only. The configured HTTPS transport remains unavailable; no alternate host,
account, upload or deployment was created. Physical iPhone acceptance and
owner release authorization remain open.
