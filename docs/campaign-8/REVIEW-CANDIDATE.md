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

The current candidate is `sacocast-campaign8-38fd0c37d713`, built from
`38fd0c37d713b64f94dfd94466803da64f67207a`, with 58 hashed datasets. It pins
SCI-002 Extension IV `318b589c62c6e2aaa3e3c335b9d3117ba1d17d40`, corrected
Extension V `e738631d0578254ab79b61042050bd6723af8bc4`/handoff `2daf200…` and
Extension VI actual source head `45a5c8ff996d06f0812d30bbb1289a67d60d1dec`.
The Extension VI handoff's declared `2daf200…` ref is retained as an explicit
correction gate. Both extensions are compact research-only consumers.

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
