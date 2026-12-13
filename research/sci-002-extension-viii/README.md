# SCI-002 Extension VIII

Archive-wide quantitative validation and decision-ready evidence for the SacoCast research campaign.

This package is research-only. It expands the previously qualified Portland threshold catalogue and preserves station, datum, quality, rights, and uncertainty boundaries. It does not change production thresholds, alerts, flood claims, roadway status, or deployment order.

## Initial quantitative product

`results/archive-wide-event-atlas.json` and `results/archive-wide-event-catalog.csv` are derived from the recovered DATA-003 normalized Portland archive and qualified historical event catalogue. The analysis covers 937,688 observation rows and 942,480 prediction rows across 2016-04-01 through 2026-12-12. It retains the Portland 12/13/14 ft MLLW thresholds and treats observed water level and same-timestamp prediction departure as separate quantities.

The source archive, Camp Ellis records, and restricted response material remain private or source-restricted. The compact products publish only derived scientific evidence and immutable source hashes.

## Reproduction

```text
python3 scripts/archive_wide_analysis.py \
  --portland-csv <qualified-portland-water-levels.csv.gz> \
  --catalog-json <historical-event-catalog.json> \
  --output-json results/archive-wide-event-atlas.json \
  --output-csv results/archive-wide-event-catalog.csv

python3 scripts/plot_archive_wide.py \
  --atlas results/archive-wide-event-atlas.json \
  --output figures/archive-wide-event-atlas.png

pytest -q research/sci-002-extension-viii/tests
```

The 2016-2023 and 2024-2026 partitions are descriptive leakage-control scaffolding for future validation. They are not a fitted model, trend estimate, return period, or independent validation result.
