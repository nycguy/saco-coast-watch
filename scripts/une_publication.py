#!/usr/bin/env python3
"""Build and verify a bounded, product-local UNE candidate publication.

The builder accepts only parsed source results; it does not acquire data.  A
failed station is retained in source health while other stations can publish,
and every station dataset is independently hashed.  This is a development
contract for future authorized UNE bytes, not an operational UNE feed.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

UTC = timezone.utc
MAX_DATASET_BYTES = 2 * 1024 * 1024


def iso(value: datetime | None = None) -> str:
    value = value or datetime.now(UTC)
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _dataset(result: dict, *, generated_at: str) -> tuple[str, str, dict] | None:
    station_id = result.get("station_id")
    if not isinstance(station_id, str) or not station_id.strip():
        return None
    records = result.get("records")
    if not isinstance(records, list) or not records:
        return None
    document = {
        "schema_version": 1,
        "source_id": "UNE_" + station_id,
        "station_id": station_id,
        "generated_at": generated_at,
        "source_url": result.get("source_url"),
        "file_name": result.get("file_name"),
        "raw_sha256": result.get("raw_sha256"),
        "headers": result.get("headers", []),
        "records": records,
        "profile": result.get("profile", {}),
        "quality_contract": "Only variable quality flag 1 is qualified; unqualified values remain visible as provenance and are not promoted to verified observations.",
    }
    raw = canonical(document)
    if len(raw.encode("utf-8")) > MAX_DATASET_BYTES:
        return None
    path = "data/une/" + station_id + ".json"
    metadata = {
        "path": path,
        "station_id": station_id,
        "source_id": document["source_id"],
        "bytes": len(raw.encode("utf-8")),
        "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        "max_bytes": MAX_DATASET_BYTES,
        "record_count": len(records),
    }
    return path, raw, metadata


def build(source_results: list[dict], *, product_id: str, generated_at: datetime | None = None) -> dict:
    if not isinstance(product_id, str) or not product_id.strip():
        raise ValueError("product_id is required for namespace isolation")
    stamp = iso(generated_at)
    datasets: dict[str, str] = {}
    metadata: dict[str, dict] = {}
    source_health: list[dict] = []
    for result in source_results:
        if not isinstance(result, dict):
            source_health.append({"status": "unavailable", "reason": "source result is not an object"})
            continue
        station_id = result.get("station_id") or result.get("source_id")
        source_health.append({
            "station_id": station_id,
            "source_url": result.get("source_url"),
            "status": result.get("status", "unavailable"),
            "reason": result.get("reason"),
            "raw_sha256": result.get("raw_sha256"),
        })
        built = _dataset(result, generated_at=stamp)
        if built is None:
            continue
        path, raw, entry = built
        datasets[path] = raw
        metadata[path] = entry
    manifest_core = {
        "protocol": "une-shared-publication-v1",
        "product_id": product_id,
        "product_namespace": product_id + ":une",
        "published_at": stamp,
        "datasets": metadata,
        "source_health": source_health,
        "failure_isolation": "A failed station remains unavailable and cannot discard independently verified station datasets.",
        "release_boundary": "development-only; no production publication or notification delivery",
    }
    publication_id = hashlib.sha256(canonical(manifest_core).encode("utf-8")).hexdigest()[:16]
    manifest = {"schema_version": 1, "publication_id": publication_id, **manifest_core}
    manifest["status"] = "available" if datasets else "unavailable"
    return {"manifest": manifest, "datasets": datasets}


def verify(publication: dict) -> dict:
    if not isinstance(publication, dict):
        raise ValueError("publication must be an object")
    manifest = publication.get("manifest")
    datasets = publication.get("datasets")
    if not isinstance(manifest, dict) or not isinstance(datasets, dict):
        raise ValueError("publication is incomplete")
    if manifest.get("protocol") != "une-shared-publication-v1":
        raise ValueError("unsupported UNE publication protocol")
    entries = manifest.get("datasets")
    if not isinstance(entries, dict) or set(entries) != set(datasets):
        raise ValueError("whole publication dataset set does not match manifest")
    for path, raw in datasets.items():
        entry = entries[path]
        if not isinstance(raw, str) or len(raw.encode("utf-8")) > int(entry.get("max_bytes", 0)):
            raise ValueError("dataset exceeds declared byte budget")
        if hashlib.sha256(raw.encode("utf-8")).hexdigest() != entry.get("sha256"):
            raise ValueError("UNE publication SHA-256 mismatch")
        document = json.loads(raw)
        if document.get("station_id") != entry.get("station_id"):
            raise ValueError("station identity mismatch")
    return manifest
