# Campaign IV Resume

Resume on branch `implementation/coastal-platform-campaign-4` from the latest durable checkpoint. Read `CAMPAIGN-STATE.json`, `PROJECT_STATE.json`, `RELEASE-READINESS.md`, and `BACKLOG.md` first.

## Current checkpoint

- Baseline: `afef969b6ff329846a3a14a28637159dbfd0845b`.
- New work: compact Portland catalog/statistics, explicit datum-safe contracts, historical explorer/comparison UI, assembled artifact updates, and deterministic tests.
- Current product remains the development-only `coastal-intelligence-platform` namespace.
- Production SacoCast and its operational acceptance cohort remain independent.

## Verified bounded data

- NOAA Portland station `8418150`, MLLW.
- Four retained event windows, 768 qualified observations.
- Ten distinct threshold episodes using equality-inclusive 12/13/14 ft thresholds.
- Source rows with missing or non-qualified quality states are excluded; gaps terminate episodes and are not interpolated.

## Immediate continuation

1. Inspect the final commit SHA and branch publication status.
2. If authorized access is available, recover packages A-I and verify each recorded SHA-256.
3. Add independently cited impact records and archived forecast pairs only when source evidence is available.
4. Keep UNE adapters fixture-only until redistribution rights are resolved.
5. Integrate terrain products only after the terrain Work session delivers authoritative AOI, datum, uncertainty, and connectivity products.

Do not declare M7 or M8 from the current bounded product.
