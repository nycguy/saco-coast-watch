# FCST-001 bounded capture plan

The reusable local path is `scripts/forecast_archive.py`. It requires HTTPS, applies a response byte budget, preserves source retrieval time and raw SHA-256, parses NWS native ISO-8601 valid intervals, atomically deduplicates runs, and enforces run/byte/retention caps. `scripts/forecast_verification.py` matches only compatible source identity, geography, variable, unit, datum, station and quality strata.

Prospective qualification, pending separate owner approval, should capture the NWS GYX RR9 product and the selected NWS grid endpoint at a bounded cadence during one declared cohort, alongside same-station observations retrieved after their valid times. Proposed cap: at most 8 captures/day/source, 90-day rolling retention, 500 runs and 25 MiB normalized archive per product. Retries are bounded to two attempts with no schedule registration in this assignment. Duplicate product IDs and unchanged raw hashes are retained once with audit counts.

Storage remains zero recurring cost: local/manual validation plus private Drive for research artifacts. Larger raw products use ordered chunks no larger than 20 MiB and are independently retrieved before analysis. No GitHub Actions schedule, Pages release, Worker/D1 change, notification, subscriber mutation or production data publication is authorized here.
