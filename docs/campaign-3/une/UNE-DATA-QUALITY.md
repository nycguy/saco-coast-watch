# UNE data-quality and normalization specification

This specification is implemented by `scripts/une_ingest.py` and is not a
claim that UNE data is currently populated in the product.

1. Preserve each raw file SHA-256, filename, source URL, station identity and
   original row values.
2. Require an offset-bearing timestamp. Store the original timestamp and
   offset, plus a UTC `observed_at`; do not interpret naive local time.
3. Treat daily files as the source-of-record candidate and monthly files as
   non-independent working copies. Deduplicate exact rows and reject conflicting
   duplicate timestamps for review.
4. Preserve each variable's raw value, parsed numeric value, quality flag,
   quality meaning and qualification status. Only flag `1` is qualified by the
   parser; flags `2`, `3`, `4`, `9`, missing flags and unknown flags remain
   visible but unqualified.
5. Missing values remain `null`/unavailable. No zero substitution, unit
   conversion, datum conversion, gap filling or correction is inferred.
6. Station metadata must supply native units, sensor identity, corrections,
   bad periods, deployment changes and datum before a variable is operational.
7. A bounded file budget is enforced before CSV interpretation. Partial files,
   malformed timestamps, unsupported schemas and station mismatches fail closed.

The test fixture under `tests/fixtures/une/` is synthetic and exists only to
test DST offsets, quality flags, duplicate handling, missing flags and byte
budgets. It is not UNE evidence.

