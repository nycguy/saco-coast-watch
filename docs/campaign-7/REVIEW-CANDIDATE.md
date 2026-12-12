# Campaign VII nonproduction review candidate

The candidate is an immutable static package with a visible Campaign VII
development-only identity. It has no production target, Worker/D1 connection,
subscriber enrollment or recurring job. Build and qualify it from the exact
implementation commit:

```bash
python3 scripts/build_campaign7_candidate.py \
  --output work/campaign7-review \
  --offline \
  --commit "$(git rev-parse HEAD)" \
  --branch implementation/coastal-platform-campaign-7
python3 scripts/qualify_campaign7_release.py work/campaign7-review
```

The artifact records `data/review-candidate.json` and includes it in the
publication hash manifest. The approved static review route is HTTPS only. A
working owner-accessible HTTPS URL must be recorded with the exact candidate
SHA and independently rendered before claiming Safari readiness. The Cloud
environment's configured preview is an authenticated owner preview, not a
public deployment; no URL is invented if its portal is unavailable.

The six-view platform is vector-first and does not require remote basemap tiles.
The accessible feature index is the source of truth if the renderer or remote
overlay is unavailable. Captured, fixture, missing, stale and research-only
states remain labelled.

The candidate is review-only. Do not upload it to Pages, enable a recurring
workflow, connect it to production alerts, or enroll a real device without
separate owner authorization.
