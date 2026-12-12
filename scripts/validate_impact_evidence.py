# IMPACT-001: Historical Coastal Impact Evidence Library

This research-only package catalogs sourced impact evidence for Saco Bay and adjacent southern Maine communities. The current priority windows are December 23, 2022 and January 10 and 13, 2024.

The package deliberately distinguishes:

- direct official or municipal reports;
- planned protective road restrictions;
- retrospective engineering records;
- independent survey-derived dune change;
- regional administrative assessments; and
- copyrighted local reporting retained as link-only leads.

No impact footprint, closure polygon, flood depth surface or damage estimate is inferred from a tide level, forecast, model output or photograph. Missing evidence remains missing.

Machine-readable files are under `data/research/impact-001/`. Run:

```bash
python scripts/validate_impact_evidence.py
pytest -q tests/test_impact_evidence.py
```

The private archive package contains compact source captures and provenance material. Private Drive identifiers are intentionally excluded from this public branch.
