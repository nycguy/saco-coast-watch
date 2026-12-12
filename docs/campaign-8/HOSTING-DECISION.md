# ENG-009 HTTPS hosting decision

## Verified state

The isolated candidate is served locally from the exact build output and passes
the pinned Chromium research smoke at 390/1440 CSS px. The configured Cloud
portal is the only existing authorized preview connection:

`https://a66b4742861c8191a513a2c095e120cb--8765--preview.chatgpt.site/`

With the server bound to `0.0.0.0:8765`, an independent permitted browser still
returned `net::ERR_TUNNEL_CONNECTION_FAILED` for `/research.html`. This is a
preview transport failure, not evidence of an application or TLS defect.

## Options and boundary

| Option | Result | Decision |
| --- | --- | --- |
| Existing Cloud HTTPS portal | Tunnel failed from permitted browser | Retry only after portal/runtime evidence changes |
| Localhost or artifact ZIP | Works locally, not owner-accessible HTTPS | Not a Safari review candidate |
| Production GitHub Pages | Would change production surface | Prohibited without separate owner authorization |
| New external host/account or DNS | Requires owner account, access and cost decision | Owner action required; not provisioned |

## Smallest owner decision

Provide an authorized isolated HTTPS preview transport, or explicitly authorize
one zero-cost hosting path with its access scope and expiry. Until then, the
sanitized candidate, exact SHA and local screenshots are review evidence only;
Safari/Home Screen/VoiceOver acceptance remains open.
