# UNE workstream decision log

| Date | Decision | Basis |
|---|---|---|
| 2026-12-11 | Treat the supplied inventory as an acquisition lead, not station metadata | Original UNE README/metadata files could not be retrieved from the managed environment |
| 2026-12-11 | Do not classify any UNE station as integrated or operational | No actual CSV, README, metadata, coordinates, units or permissions were acquired |
| 2026-12-11 | Implement a source-preserving parser and synthetic contract tests | Enables immediate engineering progress without fabricating observations or republishing restricted data |
| 2026-12-11 | Keep USGS Camp Ellis thresholds unavailable | A bounded OGC sample and station metadata were acquired through public web fetch, but the measurement datum is not mapped to MLLW and Portland thresholds do not transfer |
| 2026-12-11 | Do not contact UNE | Owner authorization is required for external communication |

