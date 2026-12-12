# Campaign VIII review candidate

Build from the exact assigned-branch commit with:

```bash
python3 scripts/build_campaign8_candidate.py --output work/campaign8-review --offline --commit "$(git rev-parse HEAD)" --branch implementation/coastal-platform-campaign-8
python3 scripts/qualify_campaign8_release.py work/campaign8-review --review-url https://<authorized-preview>/
```

The review route is `research.html` inside the assembled artifact. It is
development-only, has no production endpoint, and uses an explicit non-
observational fixture. A working HTTPS URL must be independently rendered and
recorded with the exact candidate SHA before Safari readiness can be claimed.
