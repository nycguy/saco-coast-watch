# Stretch Resource Guard Checkpoint — 2026-12-11

## Implementation

The assembled-artifact validator now enforces bounded mobile payloads for
optional intelligence assets:

| Asset | Budget | Reason |
| --- | ---: | --- |
| `data/coastal-intelligence.json` | 256 KiB | Keep progressive intelligence usable on a constrained phone connection |
| `data/coastal-history.json` | 512 KiB | Preserve a compact historical index while leaving full history external |
| `data/coastal-briefing.json` | 1,000,000 bytes | Existing briefing payload guard |

These are size guards, not scientific confidence or data-retention limits.
The validator fails closed before artifact activation if a budget is exceeded.
No data is deleted, no deployment path is changed, and no recurring service is
introduced.

## Tests

- Added deterministic over-budget fixtures for coastal intelligence and the
  historical library.
- Existing briefing over-budget, malformed JSON, schema, datum and required
  asset tests remain active.
- The full WP9 validation is rerun after this checkpoint; browser verification
  remains simulated Chromium at six responsive widths, not physical iPhone.

## Next task

Re-run the full candidate validation, then close the development campaign with
the operational acceptance and owner-release gates explicitly unresolved.
