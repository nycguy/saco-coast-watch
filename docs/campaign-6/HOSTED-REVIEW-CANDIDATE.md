# Campaign VI hosted nonproduction review candidate

The review candidate is a static artifact only. It has no production target,
no Worker/D1 connection, no subscriber enrollment and no recurring job. The
manual GitHub review workflow may package the artifact for review; it must not
be converted into a Pages deployment without separate owner authorization.

Build and serve a local HTTP candidate from the repository root:

```bash
python3 scripts/build_platform_artifact.py --output /tmp/sacocast-campaign6-review --offline
python3 scripts/qualify_campaign6_release.py /tmp/sacocast-campaign6-review
python3 -m http.server 8766 --directory /tmp/sacocast-campaign6-review
```

Review URL: `http://127.0.0.1:8766/`

The browser review must use the repository-managed Chromium executable where
available and run:

```bash
SACOCAST_BROWSER_EXECUTABLE=/workspace/.sacocast-tools/browsers/chromium-1223/chrome-linux64/chrome \
  python3 tests/campaign6_pwa_smoke.py \
  --base-url http://127.0.0.1:8766/ \
  --output-dir /tmp/campaign6-review-smoke
```

This is a review candidate, not a release or deployment approval. The
candidate’s visible boundary is “Campaign VI development-only”; unavailable
feeds, scientific gates, notifications and exact private AOI inputs remain
explicitly unavailable.
