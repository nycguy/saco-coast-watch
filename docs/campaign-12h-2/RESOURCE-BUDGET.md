# Resource budget

Campaign II keeps the existing zero-cost architecture. The archive design is bounded by source requests, maximum response bytes, maximum runs, rolling retention, and deduplication. It must not commit continuously growing raw data to Git or poll per visitor.

Measured baseline: the inherited artifact guard enforces critical mobile payload budgets and the baseline deterministic suite passed 241 Python plus 33 Node tests. Campaign II now enforces a 4 MiB per-dataset and 12 MiB aggregate independent-publication response cap before activation, with an oversized-response regression. A local browser-server step could not bind port 8765 under the managed sandbox (`PermissionError: Operation not permitted`); this is an execution limitation, not a product result.

Outstanding measurements: whole-account GitHub bandwidth/API usage, Worker/D1 quota headroom, storm-traffic peak, and long-run archive growth. These remain explicit release inputs.
