"""Small independent model for publication failure injection.

This is deliberately not imported by the product.  It verifies the release
contract: a publication is all-or-nothing, and a verified previous bundle is
preferable to a mixed or corrupt candidate.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Activation:
    mode: str
    reason: str | None = None


def activate(manifest: dict, raw: dict[str, str], last_known_good: dict | None = None, max_dataset_bytes: int = 4 * 1024 * 1024) -> Activation:
    try:
        if manifest.get("manifest_schema_version") != 1 or not manifest.get("publication_id"):
            raise ValueError("invalid manifest")
        datasets = manifest["datasets"]
        if not isinstance(datasets, dict) or not datasets:
            raise ValueError("missing datasets")
        for path, metadata in datasets.items():
            payload = raw[path]
            encoded = payload.encode("utf-8")
            if len(encoded) > max_dataset_bytes:
                raise ValueError(f"dataset exceeds cap: {path}")
            if hashlib.sha256(encoded).hexdigest() != metadata["sha256"]:
                raise ValueError(f"checksum mismatch: {path}")
            document = json.loads(payload)
            if not isinstance(document, dict):
                raise ValueError(f"malformed dataset: {path}")
        return Activation("independent")
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        if last_known_good is not None:
            return Activation("last-known-good", str(error))
        return Activation("unavailable", str(error))

