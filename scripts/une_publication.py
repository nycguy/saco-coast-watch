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
import re
from datetime import datetime, timezone

UTC = timezone.utc
MAX_DATASET_BYTES = 2 * 1024 * 1024
MAX_PUBLICATION_BYTES = 8 * 1024 * 1024
MAX_STATIONS = 32
STATION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$")
KNOWN_STATION_IDS = {
    "Spotter_RamIsland", "Spotter_BiddefordPool", "Ram_Island", "Marsh",
    "BlueSonde_JordanPoint", "BlueSonde_OOB", "BlueSonde_WoodIsland",
    "BlueSonde_GRB", "Great_Pond", "Radar_RamIsland",
}


def iso(value: datetime | None = None) -> str:
    value = value or datetime.now(UTC)
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _dataset(result: dict, *, generated_at: str) -> tuple[str, str, dict] | None:
    station_id = result.get("station_id")
    if result.get("status") != "available" or not isinstance(station_id, str) or not STATION_ID.fullmatch(station_id) or station_id not in KNOWN_STATION_IDS:
        return None
    raw_sha256 = result.get("raw_sha256")
    if not isinstance(raw_sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", raw_sha256):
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
        "raw_sha256": raw_sha256.lower(),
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
    if not isinstance(product_id, str) or not STATION_ID.fullmatch(product_id):
        raise ValueError("product_id is required for namespace isolation")
    stamp = iso(generated_at)
    datasets: dict[str, str] = {}
    metadata: dict[str, dict] = {}
    source_health: list[dict] = []
    station_ids = set()
    for result in source_results:
        if not isinstance(result, dict):
            source_health.append({"status": "unavailable", "reason": "source result is not an object"})
            continue
        station_id = result.get("station_id") or result.get("source_id")
        if station_id in station_ids:
            raise ValueError("duplicate UNE station result")
        if station_id is not None:
            station_ids.add(station_id)
        source_health.append({
            "station_id": station_id,
            "source_url": result.get("source_url"),
            "status": result.get("status", "unavailable"),
            "reason": result.get("reason"),
            "raw_sha256": result.get("raw_sha256"),
        })
        built = _dataset(result, generated_at=stamp)
        if built is None:
            source_health[-1]["status"] = "rejected" if result.get("status") == "available" else source_health[-1]["status"]
            if result.get("status") == "available":
                source_health[-1]["reason"] = "source result failed station, raw-hash, status or record trust checks"
            continue
        path, raw, entry = built
        datasets[path] = raw
        metadata[path] = entry
    total_bytes = sum(len(raw.encode("utf-8")) for raw in datasets.values())
    if len(datasets) > MAX_STATIONS or total_bytes > MAX_PUBLICATION_BYTES:
        raise ValueError("UNE publication exceeds total station or byte budget")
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
    core_keys = ("protocol", "product_id", "product_namespace", "published_at", "datasets", "source_health", "failure_isolation", "release_boundary")
    if any(key not in manifest for key in core_keys):
        raise ValueError("UNE publication manifest is incomplete")
    expected_id = hashlib.sha256(canonical({key: manifest[key] for key in core_keys}).encode("utf-8")).hexdigest()[:16]
    if manifest.get("publication_id") != expected_id:
        raise ValueError("UNE publication identity mismatch")
    entries = manifest.get("datasets")
    if not isinstance(entries, dict) or set(entries) != set(datasets):
        raise ValueError("whole publication dataset set does not match manifest")
    if len(datasets) > MAX_STATIONS or sum(len(raw.encode("utf-8")) for raw in datasets.values() if isinstance(raw, str)) > MAX_PUBLICATION_BYTES:
        raise ValueError("UNE publication exceeds total station or byte budget")
    for path, raw in datasets.items():
        entry = entries[path]
        if not isinstance(raw, str) or len(raw.encode("utf-8")) > int(entry.get("max_bytes", 0)):
            raise ValueError("dataset exceeds declared byte budget")
        if hashlib.sha256(raw.encode("utf-8")).hexdigest() != entry.get("sha256"):
            raise ValueError("UNE publication SHA-256 mismatch")
        document = json.loads(raw)
        if document.get("station_id") != entry.get("station_id") or document.get("station_id") not in KNOWN_STATION_IDS:
            raise ValueError("station identity mismatch")
    expected_status = "available" if datasets else "unavailable"
    if manifest.get("status") != expected_status:
        raise ValueError("UNE publication status does not match datasets")
    return manifest
