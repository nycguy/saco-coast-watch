#!/usr/bin/env python3
"""Validate the reversible, development-only product separation manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


RESERVED_NAMES = {"coastiq", "shorecast"}
REQUIRED_SHARED_CONTRACTS = {
    "immutable-coastal-publication-v2",
    "source-provenance-v1",
    "location-registry-v1",
}


def validate_manifest(document: dict) -> dict:
    if document.get("schema_version") != 1 or document.get("manifest_id") != "sacocast-product-manifest-v1":
        raise ValueError("unsupported product manifest")
    if document.get("status") != "development-only":
        raise ValueError("product manifest must remain development-only")
    products = document.get("products")
    if not isinstance(products, list) or len(products) < 2:
        raise ValueError("at least two product entries are required")
    ids = [item.get("id") for item in products if isinstance(item, dict)]
    if len(ids) != len(products) or len(set(ids)) != len(ids) or any(not item for item in ids):
        raise ValueError("product IDs must be present and unique")
    if document.get("default_product_id") not in ids:
        raise ValueError("default product must be registered")
    if not REQUIRED_SHARED_CONTRACTS.issubset(set(document.get("shared_contracts") or [])):
        raise ValueError("required shared contracts are missing")
    for item in products:
        name = str(item.get("display_name") or "").strip()
        if not name or name.casefold() in RESERVED_NAMES:
            raise ValueError("display names must be present and avoid reserved conflicts")
        if not str(item.get("artifact_root") or "").strip():
            raise ValueError(f"artifact root missing for {item.get('id')}")
        if item.get("id") != "sacocast" and item.get("release_boundary") != "no-production-target":
            raise ValueError("non-SacoCast products cannot point at a production target")
    protected = set(document.get("protected_resources") or [])
    if not {"main", "production-worker-d1", "production-subscribers"}.issubset(protected):
        raise ValueError("production resources must be explicitly protected")
    return {"status": "valid", "product_count": len(products), "product_ids": ids}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/products/v1.json")
    args = parser.parse_args()
    document = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = validate_manifest(document)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
