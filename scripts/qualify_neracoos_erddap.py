#!/usr/bin/env python3
"""Read-only NERACOOS ERDDAP catalog and dataset qualification runner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts.neracoos_erddap import ERDDAPConnector, ERDDAPError


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://data.neracoos.org/erddap")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dataset", action="append", default=[], help="Dataset ID to qualify; repeat for multiple datasets.")
    parser.add_argument("--variables", default="time", help="Comma-separated TableDAP selection for each requested dataset.")
    parser.add_argument("--start", default=None, help="Optional inclusive time constraint, e.g. 2026-12-11T00:00:00Z.")
    parser.add_argument("--end", default=None, help="Optional inclusive time constraint, e.g. 2026-12-12T00:00:00Z.")
    args = parser.parse_args()

    connector = ERDDAPConnector(base_url=args.base_url)
    report = {"schema_version": 1, "provider": "NERACOOS ERDDAP", "catalog": None, "datasets": [], "errors": []}
    try:
        report["catalog"] = connector.discover_catalog()
    except ERDDAPError as exc:
        report["errors"].append({"stage": "catalog", "detail": str(exc)})
    constraints = []
    if args.start:
        constraints.append(f"time>={args.start}")
    if args.end:
        constraints.append(f"time<={args.end}")
    variables = [item.strip() for item in args.variables.split(",") if item.strip()]
    for dataset in args.dataset:
        try:
            metadata = connector.get_metadata(dataset)
            data = connector.query_normalized(dataset, variables, constraints or None)
            report["datasets"].append({"dataset": dataset, "metadata": metadata, "data": data})
        except ERDDAPError as exc:
            report["errors"].append({"dataset": dataset, "detail": str(exc)})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0 if report["catalog"] is not None and not report["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
