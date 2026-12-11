# Decision log

## 2026-12-11 — Branch from cumulative tip

Campaign II branches from `88a41706920bab39c8def122da8410c8434c2045`, not `main`, preserving prior implementation and the active acceptance cohort.

## 2026-12-11 — Maturity reclassification

Prior completion labels are treated as package completion, not operational maturity. Archive, verification, maps, history, river, notifications, and advanced wave claims are reclassified in `MATURITY-REGISTER.csv`.

## 2026-12-11 — Production freeze

No merge, deploy, schedule change, D1 migration, subscriber access, notification, or cohort manipulation is permitted during Campaign II.

## 2026-12-11 — Evidence durability

Important results belong under `docs/campaign-12h-2/evidence/` or another committed path. `/tmp` is diagnostic only.
